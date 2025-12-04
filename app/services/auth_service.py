'''
Authentication service.
'''
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_refresh_token
)
from app.models.user import User, UserRole
from app.models.merchant import Merchant
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest, LoginRequest
from app.utils.exceptions import (
    UnauthorizedException,
    ConflictException,
    ValidationException
)
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class AuthService:
    '''Authentication service.'''
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
    
    async def register(self, data: RegisterRequest) -> tuple[User, str, str]:
        '''Register a new user.'''
        existing_user = await self.user_repo.get_by_email(data.email)
        if existing_user:
            logger.warning(f'Registration failed: email exists {data.email}')
            raise ConflictException(
                message='Email already registered',
                error='EMAIL_EXISTS'
            )
        
        if data.role == UserRole.MERCHANT and not data.merchant_name:
            raise ValidationException(
                message='Merchant name is required for merchant accounts',
                error='MERCHANT_NAME_REQUIRED'
            )
        
        user = User(
            name=data.name,
            email=data.email,
            password_hash=get_password_hash(data.password),
            role=data.role,
            points=0
        )
        user = await self.user_repo.create(user)
        
        if data.role == UserRole.MERCHANT:
            merchant = Merchant(
                user_id=user.id,
                name=data.merchant_name
            )
            await self.user_repo.create_merchant(merchant)
        
        await self.db.commit()
        
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        
        logger.info(f'User registered: {user.id} ({user.email})')
        
        return user, access_token, refresh_token
    
    async def login(self, data: LoginRequest) -> tuple[User, str, str]:
        '''Authenticate user and return tokens.'''
        user = await self.user_repo.get_by_email(data.email)
        
        if not user or not verify_password(data.password, user.password_hash):
            logger.warning(f'Login failed: invalid credentials {data.email}')
            raise UnauthorizedException(
                message='Invalid email or password',
                error='INVALID_CREDENTIALS'
            )
        
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        
        logger.info(f'User logged in: {user.id} ({user.email})')
        
        return user, access_token, refresh_token
    
    async def refresh_access_token(self, refresh_token: str) -> tuple[str, str]:
        '''Refresh access token.'''
        payload = verify_refresh_token(refresh_token)
        
        if not payload:
            logger.warning('Token refresh failed: invalid refresh token')
            raise UnauthorizedException(
                message='Invalid or expired refresh token',
                error='INVALID_REFRESH_TOKEN'
            )
        
        user_id = payload.get('sub')
        
        user = await self.user_repo.get_by_id(int(user_id))
        if not user:
            raise UnauthorizedException(
                message='User not found',
                error='USER_NOT_FOUND'
            )
        
        new_access_token = create_access_token(user_id)
        new_refresh_token = create_refresh_token(user_id)
        
        logger.info(f'Token refreshed: {user_id}')
        
        return new_access_token, new_refresh_token
