from typing import Optional, List
from fastapi import Depends, HTTPException, Header, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models.models import User, Business, BusinessUser

security_scheme = HTTPBearer(auto_error=False)

def get_current_user(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db)
) -> User:
    if not auth:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_token(auth.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    return user

def get_current_business_context(
    x_business_id: Optional[str] = Header(None, alias="X-Business-ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Business:
    if current_user.is_superuser and x_business_id:
        biz = db.query(Business).filter(Business.id == x_business_id).first()
        if biz:
            return biz

    # If no business ID header passed, pick the first business user belongs to
    if not x_business_id:
        assoc = db.query(BusinessUser).filter(BusinessUser.user_id == current_user.id).first()
        if not assoc:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User is not associated with any business",
            )
        return assoc.business

    # If business ID is provided, verify user belongs to this tenant
    assoc = db.query(BusinessUser).filter(
        BusinessUser.user_id == current_user.id,
        BusinessUser.business_id == x_business_id
    ).first()
    
    if not assoc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to requested business tenant",
        )
        
    return assoc.business

def require_roles(allowed_roles: List[str]):
    def role_checker(
        current_user: User = Depends(get_current_user),
        business: Business = Depends(get_current_business_context),
        db: Session = Depends(get_db)
    ) -> BusinessUser:
        if current_user.is_superuser:
            # Create a virtual owner association
            return BusinessUser(user_id=current_user.id, business_id=business.id, role="owner")
            
        assoc = db.query(BusinessUser).filter(
            BusinessUser.user_id == current_user.id,
            BusinessUser.business_id == business.id
        ).first()
        
        if not assoc or assoc.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Action requires one of roles: {allowed_roles}",
            )
        return assoc
    return role_checker
