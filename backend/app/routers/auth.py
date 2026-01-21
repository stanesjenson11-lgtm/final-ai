"""
Authentication router - user login, registration, token management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from datetime import timedelta
from ..core.database import get_db
from ..core.auth import create_access_token, verify_password, get_password_hash
from ..models.user import User, UserRole
from ..models.tenant import Tenant

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    tenant_id: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    tenant_name: str


@router.post("/login", response_model=LoginResponse)
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    """Login user"""
    
    user = db.query(User).filter(User.email == req.email).first()
    
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    # Create token
    access_token = create_access_token(
        user_id=str(user.id),
        tenant_id=str(user.tenant_id),
        role=user.role.value,
        expires_delta=timedelta(hours=24)
    )
    
    return {
        "access_token": access_token,
        "user_id": str(user.id),
        "tenant_id": str(user.tenant_id),
    }


@router.post("/register", response_model=LoginResponse)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """Register new user and tenant"""
    
    # Check if user exists
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    try:
        # Create tenant
        tenant = Tenant(
            name=req.tenant_name,
            email=req.email,
        )
        db.add(tenant)
        db.flush()
        
        # Create user (owner of tenant)
        user = User(
            email=req.email,
            hashed_password=get_password_hash(req.password),
            tenant_id=tenant.id,
            first_name=req.first_name,
            last_name=req.last_name,
            role=UserRole.OWNER,
            is_active=True,
            is_verified=True,
        )
        db.add(user)
        db.commit()
        
        # Create token
        access_token = create_access_token(
            user_id=str(user.id),
            tenant_id=str(tenant.id),
            role=UserRole.OWNER.value,
            expires_delta=timedelta(hours=24)
        )
        
        return {
            "access_token": access_token,
            "user_id": str(user.id),
            "tenant_id": str(tenant.id),
        }
    
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/me")
async def get_current_user(
    current_user: dict = Depends(lambda: None)
):
    """Get current user info"""
    return current_user
