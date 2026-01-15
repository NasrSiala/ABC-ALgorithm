"""
Authentication Routes
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from datetime import timedelta
from typing import Optional
import logging

from ..auth import (
    create_access_token,
    verify_password,
    get_password_hash,
    get_current_user,
    TokenData
)
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


class LoginRequest(BaseModel):
    """Login request model"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """Login response model"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RegisterRequest(BaseModel):
    """User registration request"""
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserResponse(BaseModel):
    """User profile response"""
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None


# In-memory user store (replace with database in production)
# This is just for demonstration - DO NOT use in production
# Note: Pre-computed hashes to avoid calling get_password_hash at import time
# which causes issues with passlib/bcrypt version compatibility
# Password for admin is "admin123", for user is "user123"
fake_users_db = {
    "admin": {
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User",
        # Pre-computed hash for "admin123" - Change in production!
        "hashed_password": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.qV6f5j1Ynv5yXi",
        "disabled": False,
        "scopes": ["admin", "read", "write"]
    },
    "user": {
        "username": "user",
        "email": "user@example.com",
        "full_name": "Regular User",
        # Pre-computed hash for "user123" - Change in production!
        "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW",
        "disabled": False,
        "scopes": ["read"]
    }
}


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """
    Authenticate user with username and password
    
    Args:
        username: Username
        password: Plain text password
        
    Returns:
        User dict if authentication successful, None otherwise
    """
    user = fake_users_db.get(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    if user.get("disabled"):
        return None
    return user


@router.post("/login", response_model=LoginResponse)
async def login(credentials: LoginRequest):
    """
    Login endpoint - returns JWT access token
    
    Args:
        credentials: Username and password
        
    Returns:
        Access token and expiration info
        
    Raises:
        HTTPException: If authentication fails
    """
    user = authenticate_user(credentials.username, credentials.password)
    
    if not user:
        logger.warning(f"Failed login attempt for username: {credentials.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"], "scopes": user.get("scopes", [])},
        expires_delta=access_token_expires
    )
    
    logger.info(f"Successful login for username: {credentials.username}")
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: RegisterRequest):
    """
    User registration endpoint
    
    Args:
        user_data: User registration data
        
    Returns:
        Created user info
        
    Raises:
        HTTPException: If username already exists
    """
    # Check if user already exists
    if user_data.username in fake_users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    fake_users_db[user_data.username] = {
        "username": user_data.username,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "hashed_password": hashed_password,
        "disabled": False,
        "scopes": ["read"]  # Default scope
    }
    
    logger.info(f"New user registered: {user_data.username}")
    
    return UserResponse(
        username=user_data.username,
        email=user_data.email,
        full_name=user_data.full_name
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: TokenData = Depends(get_current_user)):
    """
    Get current authenticated user info
    
    Args:
        current_user: Current user from JWT token
        
    Returns:
        User profile information
    """
    user = fake_users_db.get(current_user.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        username=user["username"],
        email=user.get("email"),
        full_name=user.get("full_name")
    )


@router.post("/logout")
async def logout(current_user: TokenData = Depends(get_current_user)):
    """
    Logout endpoint (client should discard token)
    
    Note: JWT tokens cannot be invalidated server-side without additional infrastructure.
    Implement token blacklisting or short expiration times for better security.
    
    Args:
        current_user: Current user from JWT token
        
    Returns:
        Success message
    """
    logger.info(f"User logged out: {current_user.username}")
    return {"message": "Successfully logged out. Please discard your access token."}


@router.post("/refresh")
async def refresh_token(current_user: TokenData = Depends(get_current_user)):
    """
    Refresh access token
    
    Args:
        current_user: Current user from JWT token
        
    Returns:
        New access token
    """
    user = fake_users_db.get(current_user.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create new token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"], "scopes": user.get("scopes", [])},
        expires_delta=access_token_expires
    )
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
