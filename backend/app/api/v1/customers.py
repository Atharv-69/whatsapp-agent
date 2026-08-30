from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, Customer
from app.schemas.schemas import CustomerResponse, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("", response_model=List[CustomerResponse])
def list_customers(
    search: Optional[str] = Query(None),
    lead_status: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    query = db.query(Customer).filter(Customer.business_id == business.id)

    if search:
        query = query.filter(
            (Customer.name.ilike(f"%{search}%")) |
            (Customer.wa_id.ilike(f"%{search}%")) |
            (Customer.phone_number.ilike(f"%{search}%"))
        )
    if lead_status:
        query = query.filter(Customer.lead_status == lead_status)

    customers = query.order_by(Customer.last_seen_at.desc()).offset(offset).limit(limit).all()
    return customers

@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: str,
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == business.id
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: str,
    req: CustomerUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.business_id == business.id
    ).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)
    return customer
