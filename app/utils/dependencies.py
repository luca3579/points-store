'''
FastAPI dependencies for authentication and authorization.
'''
from typing import Callable
from functools import wraps

from fastapi import Depends, HTTPException, status, Request, Cookie
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_access_token, verify_refresh_token
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.utils.exceptions import UnauthorizedException, ForbiddenException
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# HTTP Bearer security scheme
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    '''
    Dependency to get the current authenticated user.
    
    Validates the JWT access token and returns the user.
    '''
    if not credentials:
        logger.warning('No credentials provided')
        raise UnauthorizedException(message='Missing authentication token')
    
    token = credentials.credentials
    payload = verify_access_token(token)
    
    if not payload:
        logger.warning('Invalid access token')
        raise UnauthorizedException(message='Invalid or expired token')
    
    user_id = payload.get('sub')
    if not user_id:
        logger.warning('Token missing subject')
        raise UnauthorizedException(message='Invalid token payload')
    
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(int(user_id))
    
    if not user:
        logger.warning(f'User not found: {user_id}')
        raise UnauthorizedException(message='User not found')
    
    return user


async def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User | None:
    '''
    Optional dependency to get the current user.
    Returns None if not authenticated.
    '''
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials, db)
    except UnauthorizedException:
        return None


async def get_refresh_token_from_cookie(
    refresh_token: str | None = Cookie(default=None, alias='refresh_token')
) -> str | None:
    '''Get refresh token from HTTP-only cookie.'''
    return refresh_token


def require_role(*roles: UserRole) -> Callable:
    '''
    Dependency factory to require specific user roles.
    
    Usage:
        @router.get('/merchant/products')
        async def get_products(
            user: User = Depends(require_role(UserRole.MERCHANT))
        ):
            ...
    '''
    async def role_checker(
        user: User = Depends(get_current_user)
    ) -> User:
        if user.role not in roles:
            logger.warning(
                f'Access denied: user {user.id} role {user.role} '
                f'not in required roles {roles}'
            )
            raise ForbiddenException(
                message=f'此操作需要 {', '.join(r.value for r in roles)} 權限'
            )
        return user
    
    return role_checker


async def get_merchant_user(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> User:
    '''
    Dependency to get a merchant user with their merchant profile.
    '''
    if user.role != UserRole.MERCHANT:
        raise ForbiddenException(message='此操作需要商家權限')
    
    user_repo = UserRepository(db)
    user_with_merchant = await user_repo.get_with_merchant(user.id)
    
    if not user_with_merchant or not user_with_merchant.merchant:
        raise ForbiddenException(message='商家資料不存在')
    
    return user_with_merchant
