from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db, User
from app.schemas import UserLogin, UserSignup, Token, MessageResponse, SignupResponse
from app.auth import (
    verify_password, get_password_hash, create_access_token, 
    generate_verification_token
)
from app.email_service import send_verification_email_dev
from datetime import timedelta

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/ops/login", response_model=Token)
async def ops_login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login for Ops Users"""
    user = db.query(User).filter(
        User.email == user_data.email,
        User.user_type == "ops"
    ).first()
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/client/signup", response_model=SignupResponse)
async def client_signup(user_data: UserSignup, db: Session = Depends(get_db)):
    """Sign up for Client Users"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Generate verification token
    verification_token = generate_verification_token()
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_password,
        user_type="client",
        verification_token=verification_token
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Send verification email (development version)
    await send_verification_email_dev(user_data.email, verification_token)
    
    verification_url = f"http://localhost:8000/api/auth/verify-email?token={verification_token}"
    
    return SignupResponse(
        message="Account created successfully. Please check your email for verification.",
        verification_url=verification_url,
        user_id=new_user.id
    )

@router.get("/verify-email", response_model=MessageResponse)
async def verify_email(token: str, db: Session = Depends(get_db)):
    """Verify email address"""
    user = db.query(User).filter(User.verification_token == token).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification token"
        )
    
    if user.is_verified:
        return MessageResponse(message="Email already verified")
    
    # Verify user
    user.is_verified = True
    user.verification_token = None
    db.commit()
    
    return MessageResponse(message="Email verified successfully. You can now login.")

@router.post("/client/login", response_model=Token)
async def client_login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login for Client Users"""
    user = db.query(User).filter(
        User.email == user_data.email,
        User.user_type == "client"
    ).first()
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your email before logging in"
        )
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
