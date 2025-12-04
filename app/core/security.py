'''
Security module for password hashing and JWT handling.
'''
from datetime import datetime, timedelta, timezone
from typing import Optional
import uuid

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    '''Verify a password against a hash.'''
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    '''Hash a password.'''
    return pwd_context.hash(password)


def create_access_token(user_id: int) -> str:
    '''Create an access token.'''
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    
    payload = {
        'sub': str(user_id),
        'system_id': settings.system_id,
        'token_type': 'access',
        'jti': str(uuid.uuid4()),
        'exp': expire,
        'iat': now
    }
    
    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )


def create_refresh_token(user_id: int) -> str:
    '''Create a refresh token.'''
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.refresh_token_expire_days)
    
    payload = {
        'sub': str(user_id),
        'system_id': settings.system_id,
        'token_type': 'refresh',
        'jti': str(uuid.uuid4()),
        'exp': expire,
        'iat': now
    }
    
    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )


def decode_token(token: str) -> Optional[dict]:
    '''Decode a JWT token.'''
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError:
        return None


def verify_access_token(token: str) -> Optional[dict]:
    '''Verify an access token.'''
    payload = decode_token(token)
    if payload and payload.get('token_type') == 'access':
        return payload
    return None


def verify_refresh_token(token: str) -> Optional[dict]:
    '''Verify a refresh token.'''
    payload = decode_token(token)
    if payload and payload.get('token_type') == 'refresh':
        return payload
    return None
