from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, BusinessRule
from app.schemas.schemas import BusinessRuleResponse, BusinessRuleUpdate

router = APIRouter(prefix="/rules", tags=["Business AI Rules"])

@router.get("", response_model=BusinessRuleResponse)
def get_business_rules(
    business: Business = Depends(get_current_business_context),
    db: Session = Depends(get_db)
):
    rules = business.rules
    if not rules:
        rules = BusinessRule(
            business_id=business.id,
            tone="Professional",
            languages_supported_json=["English", "Hindi", "Hinglish"],
            max_discount_pct=10.0,
            never_rules_json=["Never invent pricing, discounts, or policies"],
            always_rules_json=["Answer accurately from approved knowledge"]
        )
        db.add(rules)
        db.commit()
        db.refresh(rules)
    return rules

@router.put("", response_model=BusinessRuleResponse)
def update_business_rules(
    req: BusinessRuleUpdate,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    rules = business.rules
    if not rules:
        rules = BusinessRule(business_id=business.id)
        db.add(rules)

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rules, field, value)

    db.commit()
    db.refresh(rules)
    return rules
