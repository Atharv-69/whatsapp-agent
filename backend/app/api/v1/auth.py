import re
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.tenant import get_current_user
from app.models.models import (
    User, Business, BusinessUser, BusinessType, WhatsAppAccount,
    BusinessRule, FAQ, LeadQualificationField
)
from app.schemas.schemas import (
    UserLogin, UserRegister, Token, UserResponse, BusinessResponse
)
from app.services.templates.seed_templates import seed_business_types, TEMPLATES_DATA

from app.services.knowledge.approval import KnowledgeApprovalService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=Token)
def register_user(req: UserRegister, db: Session = Depends(get_db)):
    # Check if email exists
    existing_user = db.query(User).filter(User.email == req.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )

    # Ensure business types are seeded
    seed_business_types(db)

    # Create User
    user = User(
        email=req.email,
        hashed_password=get_password_hash(req.password),
        full_name=req.full_name,
        is_active=True
    )
    db.add(user)
    db.flush()

    # Generate slug from business name
    slug = re.sub(r'[^a-zA-Z0-9]+', '-', req.business_name.lower()).strip('-')
    if not slug:
        slug = f"biz-{user.id[:8]}"
    
    # Ensure slug uniqueness
    existing_biz = db.query(Business).filter(Business.slug == slug).first()
    if existing_biz:
        slug = f"{slug}-{user.id[:4]}"

    # Lookup BusinessType
    btype_key = req.business_type_key or "custom"
    btype = db.query(BusinessType).filter(BusinessType.key == btype_key).first()
    if not btype:
        btype = db.query(BusinessType).filter(BusinessType.key == "custom").first()

    # Create Business
    business = Business(
        name=req.business_name,
        slug=slug,
        business_type_id=btype.id if btype else None,
        status="active",
        description=f"Welcome to {req.business_name}",
        email=req.email
    )
    db.add(business)
    db.flush()

    # Create BusinessUser (Owner)
    biz_user = BusinessUser(
        user_id=user.id,
        business_id=business.id,
        role="owner"
    )
    db.add(biz_user)

    # Create WhatsAppAccount (default mock provider for instant testing)
    wa_account = WhatsAppAccount(
        business_id=business.id,
        phone_number_id=f"phone_{business.id[:8]}",
        display_phone_number="+91 98765 43210",
        provider="mock",
        is_active=True
    )
    db.add(wa_account)

    # Seed initial business rules from template
    default_rules = btype.default_rules_json if btype else {}
    biz_rule = BusinessRule(
        business_id=business.id,
        tone=default_rules.get("tone", "Professional"),
        max_discount_pct=default_rules.get("max_discount_pct", 10.0),
        never_rules_json=default_rules.get("never_rules", ["Never fabricate pricing or unverified information"]),
        always_rules_json=default_rules.get("always_rules", ["Answer accurately from approved business knowledge"]),
        discount_rules_json={"max_discount": default_rules.get("max_discount_pct", 10.0)}
    )
    db.add(biz_rule)

    # Seed initial FAQs and chunk them into vector store
    if btype and btype.default_faqs_json:
        for faq_item in btype.default_faqs_json:
            db.add(FAQ(
                business_id=business.id,
                question=faq_item["question"],
                answer=faq_item["answer"],
                category=faq_item.get("category", "General"),
                approval_status="approved",
                is_active=True
            ))
            # Also chunk into knowledge vector store
            KnowledgeApprovalService.ingest_and_chunk_source(
                db=db,
                business_id=business.id,
                source_type="faq",
                title=f"FAQ: {faq_item['question'][:60]}",
                content=f"Q: {faq_item['question']}\nA: {faq_item['answer']}",
                approval_status="approved"
            )

    # Seed initial qualification fields from template
    if btype and btype.default_qualification_fields_json:
        for fld in btype.default_qualification_fields_json:
            db.add(LeadQualificationField(
                business_id=business.id,
                field_key=fld["field_key"],
                question_prompt=fld["question_prompt"],
                is_required=fld.get("is_required", False),
                priority=fld.get("priority", 1)
            ))

    db.commit()
    db.refresh(user)
    db.refresh(business)

    # Create JWT
    token = create_access_token(
        subject=user.id,
        extra_claims={"email": user.email, "business_id": business.id}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
        "business": business
    }

@router.post("/login", response_model=Token)
def login_user(req: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Get associated business
    assoc = db.query(BusinessUser).filter(BusinessUser.user_id == user.id).first()
    business = assoc.business if assoc else None

    token = create_access_token(
        subject=user.id,
        extra_claims={"email": user.email, "business_id": business.id if business else None}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
        "business": business
    }

@router.get("/me")
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    assoc = db.query(BusinessUser).filter(BusinessUser.user_id == current_user.id).first()
    business = assoc.business if assoc else None
    role = assoc.role if assoc else "owner"
    
    return {
        "user": current_user,
        "business": business,
        "role": role
    }
