from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, Enquiry, Customer
from app.schemas.schemas import EnquiryResponse, EnquiryUpdate, EnquiryCreate

router = APIRouter(prefix="/enquiries", tags=["Enquiries"])

@router.get("", response_model=List[EnquiryResponse])
def list_enquiries(
    status: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    query = db.query(Enquiry).options(
        joinedload(Enquiry.customer)
    ).filter(Enquiry.business_id == business.id)

    if status:
        query = query.filter(Enquiry.status == status)

    enquiries = query.order_by(Enquiry.created_at.desc()).offset(offset).limit(limit).all()
    return enquiries

@router.post("", response_model=EnquiryResponse)
def create_enquiry(
    req: EnquiryCreate,
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.business_id == business.id,
        Customer.wa_id == req.customer_wa_id
    ).first()

    if not customer:
        customer = Customer(
            business_id=business.id,
            wa_id=req.customer_wa_id,
            name=req.customer_name or "Customer",
            phone_number=req.customer_wa_id
        )
        db.add(customer)
        db.flush()

    enquiry = Enquiry(
        business_id=business.id,
        customer_id=customer.id,
        requested_date=req.requested_date,
        requested_time=req.requested_time,
        purpose=req.purpose,
        notes=req.notes,
        status="PENDING"
    )
    db.add(enquiry)
    db.commit()
    db.refresh(enquiry)
    return enquiry

@router.put("/{enquiry_id}", response_model=EnquiryResponse)
def update_enquiry(
    enquiry_id: str,
    req: EnquiryUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    enquiry = db.query(Enquiry).filter(
        Enquiry.id == enquiry_id,
        Enquiry.business_id == business.id
    ).first()

    if not enquiry:
        raise HTTPException(status_code=404, detail="Enquiry not found")

    enquiry.status = req.status
    if req.admin_response is not None:
        enquiry.admin_response = req.admin_response
    if req.requested_date is not None:
        enquiry.requested_date = req.requested_date
    if req.requested_time is not None:
        enquiry.requested_time = req.requested_time
    if req.notes is not None:
        enquiry.notes = req.notes

    db.commit()
    db.refresh(enquiry)
    return enquiry
