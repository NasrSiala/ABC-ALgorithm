"""
Authentication and Authorization
"""

from datetime import datetime, timedelta
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
import logging

from .config import settings

logger = logging.getLogger(__name__)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer token scheme
security = HTTPBearer()


class TokenData(BaseModel):
    """Token payload data"""
    username: Optional[str] = None
    scopes: list[str] = []


class User(BaseModel):
    """User model"""
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: bool = False
    scopes: list[str] = []


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generate password hash"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT access token
    
    Args:
        data: Payload data to encode
        expires_delta: Token expiration time
        
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> TokenData:
    """
    Decode and validate JWT token
    
    Args:
        token: JWT token string
        
    Returns:
        TokenData object
        
    Raises:
        HTTPException: If token is invalid
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        
        scopes = payload.get("scopes", [])
        token_data = TokenData(username=username, scopes=scopes)
        return token_data
        
    except JWTError as e:
        logger.warning(f"JWT decode error: {e}")
        raise credentials_exception


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> TokenData:
    """
    Dependency to get current authenticated user
    
    Args:
        credentials: HTTP Bearer token credentials
        
    Returns:
        TokenData with user information
        
    Raises:
        HTTPException: If authentication fails
    """
    token = credentials.credentials
    return decode_access_token(token)


async def require_scope(required_scope: str):
    """
    Dependency to require specific scope
    
    Args:
        required_scope: Required scope string
        
    Returns:
        Dependency function
    """
    async def scope_checker(user: TokenData = Depends(get_current_user)) -> TokenData:
        if required_scope not in user.scopes:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required scope: {required_scope}"
            )
        return user
    
    return scope_checker


# Optional authentication (allows both authenticated and anonymous access)
async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
) -> Optional[TokenData]:
    """
    Optional authentication dependency
    
    Args:
        credentials: Optional HTTP Bearer token credentials
        
    Returns:
        TokenData if authenticated, None if not
    """
    if credentials is None:
        return None
    
    try:
        token = credentials.credentials
        return decode_access_token(token)
    except HTTPException:
        return None


# API Key authentication (alternative to JWT)
class APIKeyAuth:
    """API Key authentication"""
    
    def __init__(self, api_keys: dict[str, str] = None):
        """
        Initialize API key authenticator
        
        Args:
            api_keys: Dict mapping API keys to usernames
        """
        self.api_keys = api_keys or {}
    
    async def __call__(self, api_key: str = Depends(HTTPBearer())) -> str:
        """
        Validate API key
        
        Args:
            api_key: API key from request header
            
        Returns:
            Username associated with API key
            
        Raises:
            HTTPException: If API key is invalid
        """
        if api_key.credentials not in self.api_keys:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key"
            )
        
        return self.api_keys[api_key.credentials]


# Example usage in routes:
"""
from fastapi import APIRouter, Depends
from .auth import get_current_user, require_scope, TokenData

router = APIRouter()

@router.get("/protected")
async def protected_route(user: TokenData = Depends(get_current_user)):
    return {"message": f"Hello {user.username}"}

@router.get("/admin-only")
async def admin_route(user: TokenData = Depends(require_scope("admin"))):
    return {"message": "Admin access granted"}

@router.get("/optional-auth")
async def optional_route(user: Optional[TokenData] = Depends(get_current_user_optional)):
    if user:
        return {"message": f"Hello {user.username}"}
    return {"message": "Hello anonymous"}
"""
