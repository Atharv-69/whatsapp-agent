from typing import List, Optional
from pydantic import BaseModel, EmailStr
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_password_hash
from app.core.tenant import get_current_business_context, require_roles
from app.models.models import Business, User, BusinessUser

router = APIRouter(prefix="/team", tags=["Team & RBAC"])

class TeamMemberInvite(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: str = "admin"  # 'owner' or 'admin'

class TeamMemberResponse(BaseModel):
    id: str
    user_id: str
    email: str
    full_name: Optional[str]
    role: str
    created_at: str

@router.get("", response_model=List[TeamMemberResponse])
def list_team_members(
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner", "admin"])),
    db: Session = Depends(get_db)
):
    members = db.query(BusinessUser).filter(BusinessUser.business_id == business.id).all()
    results = []
    for m in members:
        results.append({
            "id": m.id,
            "user_id": m.user.id,
            "email": m.user.email,
            "full_name": m.user.full_name,
            "role": m.role,
            "created_at": m.created_at.isoformat()
        })
    return results

@router.post("", response_model=TeamMemberResponse)
def add_team_member(
    req: TeamMemberInvite,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner"])),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        user = User(
            email=req.email,
            hashed_password=get_password_hash(req.password),
            full_name=req.full_name
        )
        db.add(user)
        db.flush()

    existing_assoc = db.query(BusinessUser).filter(
        BusinessUser.user_id == user.id,
        BusinessUser.business_id == business.id
    ).first()

    if existing_assoc:
        raise HTTPException(status_code=400, detail="User is already a member of this business")

    assoc = BusinessUser(
        user_id=user.id,
        business_id=business.id,
        role=req.role if req.role in ("owner", "admin") else "admin"
    )
    db.add(assoc)
    db.commit()
    db.refresh(assoc)

    return {
        "id": assoc.id,
        "user_id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": assoc.role,
        "created_at": assoc.created_at.isoformat()
    }

@router.delete("/{member_id}")
def remove_team_member(
    member_id: str,
    business: Business = Depends(get_current_business_context),
    membership=Depends(require_roles(["owner"])),
    db: Session = Depends(get_db)
):
    assoc = db.query(BusinessUser).filter(
        BusinessUser.id == member_id,
        BusinessUser.business_id == business.id
    ).first()

    if not assoc:
        raise HTTPException(status_code=404, detail="Team member not found")

    if assoc.role == "owner" and db.query(BusinessUser).filter(
        BusinessUser.business_id == business.id,
        BusinessUser.role == "owner"
    ).count() <= 1:
        raise HTTPException(status_code=400, detail="Cannot remove the only owner of the business")

    db.delete(assoc)
    db.commit()
    return {"status": "success", "message": "Team member removed"}
