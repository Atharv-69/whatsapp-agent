from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, BusinessType, BusinessRule, FAQ, LeadQualificationField, WhatsAppAccount
from app.schemas.schemas import BusinessResponse, BusinessUpdate, BusinessTypeResponse, WhatsAppAccountResponse, WhatsAppAccountUpdate

router = APIRouter(prefix="/businesses", tags=["Businesses"])

@router.get("/me", response_model=BusinessResponse)
def get_my_business(business: Business = Depends(get_current_business_context)):
    return business

@router.put("/me", response_model=BusinessResponse)
def update_my_business(
    req: BusinessUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(business, field, value)
    db.commit()
    db.refresh(business)
    return business

@router.get("/templates", response_model=List[BusinessTypeResponse])
def list_business_templates(db: Session = Depends(get_db)):
    types = db.query(BusinessType).all()
    return types

@router.get("/whatsapp-account", response_model=Optional[WhatsAppAccountResponse])
def get_whatsapp_account(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    account = db.query(WhatsAppAccount).filter(
        WhatsAppAccount.business_id == business.id,
        WhatsAppAccount.is_active == True
    ).first()
    return account

@router.put("/whatsapp-account", response_model=WhatsAppAccountResponse)
def update_whatsapp_account(
    req: WhatsAppAccountUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner"])),
    db: Session = Depends(get_db)
):
    account = db.query(WhatsAppAccount).filter(
        WhatsAppAccount.business_id == business.id
    ).first()

    if not account:
        account = WhatsAppAccount(
            business_id=business.id,
            phone_number_id=req.phone_number_id or f"phone_{business.id[:8]}",
            provider=req.provider or "mock"
        )
        db.add(account)

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(account, field, value)

    db.commit()
    db.refresh(account)
    return account
