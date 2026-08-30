from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, Lead, LeadQualificationField, Customer
from app.schemas.schemas import (
    LeadResponse, LeadUpdate, LeadQualificationFieldCreate, LeadQualificationFieldResponse
)

router = APIRouter(prefix="/leads", tags=["Leads"])

@router.get("", response_model=List[LeadResponse])
def list_leads(
    status: Optional[str] = Query(None),
    min_score: Optional[int] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    query = db.query(Lead).options(
        joinedload(Lead.customer)
    ).filter(Lead.business_id == business.id)

    if status:
        query = query.filter(Lead.status == status)
    if min_score is not None:
        query = query.filter(Lead.score >= min_score)

    leads = query.order_by(Lead.score.desc(), Lead.updated_at.desc()).offset(offset).limit(limit).all()
    return leads

@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(
    lead_id: str,
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).options(
        joinedload(Lead.customer)
    ).filter(
        Lead.id == lead_id,
        Lead.business_id == business.id
    ).first()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: str,
    req: LeadUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.business_id == business.id
    ).first()

    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)

    # Sync to customer if status updated
    if req.status:
        customer = db.query(Customer).filter(Customer.id == lead.customer_id).first()
        if customer:
            customer.lead_status = req.status
            if req.score:
                customer.lead_score = req.score

    db.commit()
    db.refresh(lead)
    return lead

@router.get("/qualification/fields", response_model=List[LeadQualificationFieldResponse])
def list_qualification_fields(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    fields = db.query(LeadQualificationField).filter(
        LeadQualificationField.business_id == business.id
    ).order_by(LeadQualificationField.priority.asc()).all()
    return fields

@router.post("/qualification/fields", response_model=LeadQualificationFieldResponse)
def create_qualification_field(
    req: LeadQualificationFieldCreate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    field = LeadQualificationField(
        business_id=business.id,
        field_key=req.field_key,
        question_prompt=req.question_prompt,
        field_type=req.field_type,
        is_required=req.is_required,
        priority=req.priority,
        options_json=req.options_json or []
    )
    db.add(field)
    db.commit()
    db.refresh(field)
    return field

@router.delete("/qualification/fields/{field_id}")
def delete_qualification_field(
    field_id: str,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner"])),
    db: Session = Depends(get_db)
):
    field = db.query(LeadQualificationField).filter(
        LeadQualificationField.id == field_id,
        LeadQualificationField.business_id == business.id
    ).first()

    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    db.delete(field)
    db.commit()
    return {"status": "success", "message": "Qualification field deleted"}
