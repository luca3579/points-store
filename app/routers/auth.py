'''
Authentication router for login, registration, and token refresh.
'''
from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.config import settings
from app.services.auth_service import AuthService
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    LoginResponse,
    TokenResponse
)
from app.schemas.common import SuccessResponse
from app.utils.response import success_response
from app.utils.dependencies import get_refresh_token_from_cookie
from app.utils.exceptions import UnauthorizedException

router = APIRouter(prefix='/auth', tags=['auth'])


@router.post(
    '/register',
    response_model=SuccessResponse[LoginResponse],
    summary='用戶註冊',
    description='註冊新用戶帳號。可選擇註冊為一般用戶或商家。'
)
async def register(
    data: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    '''Register a new user.'''
    auth_service = AuthService(db)
    user, access_token, refresh_token = await auth_service.register(data)
    
    # Set refresh token in HttpOnly cookie
    response.set_cookie(
        key='refresh_token',
        value=refresh_token,
        httponly=True,
        secure=settings.environment != 'development',
        samesite='lax',
        path='/',
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60
    )
    
    return success_response({
        'access_token': access_token,
        'token_type': 'bearer',
        'expires_in': settings.access_token_expire_minutes * 60,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role.value,
            'points': user.points
        }
    })


@router.post(
    '/login',
    response_model=SuccessResponse[LoginResponse],
    summary='用戶登入',
    description='使用電子郵件和密碼登入。'
)
async def login(
    data: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    '''Authenticate user and return tokens.'''
    auth_service = AuthService(db)
    user, access_token, refresh_token = await auth_service.login(data)
    
    # Set refresh token in HttpOnly cookie
    response.set_cookie(
        key='refresh_token',
        value=refresh_token,
        httponly=True,
        secure=settings.environment != 'development',
        samesite='lax',
        path='/',
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60
    )
    
    return success_response({
        'access_token': access_token,
        'token_type': 'bearer',
        'expires_in': settings.access_token_expire_minutes * 60,
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role.value,
            'points': user.points
        }
    })


@router.post(
    '/refresh',
    response_model=SuccessResponse[TokenResponse],
    summary='刷新 Token',
    description='使用 Refresh Token 獲取新的 Access Token。'
)
async def refresh_token(
    response: Response,
    refresh_token: str | None = Depends(get_refresh_token_from_cookie),
    db: AsyncSession = Depends(get_db)
):
    '''Refresh access token using refresh token from cookie.'''
    if not refresh_token:
        raise UnauthorizedException(
            message='Refresh token 不存在',
            error='MISSING_REFRESH_TOKEN'
        )
    
    auth_service = AuthService(db)
    new_access_token, new_refresh_token = await auth_service.refresh_access_token(
        refresh_token
    )
    
    # Update refresh token cookie
    response.set_cookie(
        key='refresh_token',
        value=new_refresh_token,
        httponly=True,
        secure=settings.environment != 'development',
        samesite='lax',
        path='/',
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60
    )
    
    return success_response({
        'access_token': new_access_token,
        'token_type': 'bearer',
        'expires_in': settings.access_token_expire_minutes * 60
    })


@router.post(
    '/logout',
    summary='用戶登出',
    description='清除 Refresh Token cookie。'
)
async def logout(response: Response):
    '''Logout user by clearing refresh token cookie.'''
    response.delete_cookie(
        key='refresh_token',
        path='/'
    )
    
    return success_response({'message': '登出成功'})
