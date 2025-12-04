'''
Application configuration module.
'''
from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    '''Application settings.'''
    
    # Application
    app_name: str = 'Points Store'
    app_version: str = '1.0.0'
    debug: bool = False
    environment: str = 'development'
    host: str = '0.0.0.0'
    port: int = 8000
    docs_url: Optional[str] = '/docs'
    redoc_url: Optional[str] = '/redoc'
    
    # Database
    database_url: str = 'sqlite+aiosqlite:///./points_store.db'
    
    # JWT
    jwt_secret_key: str = 'your-super-secret-key-change-in-production'
    jwt_algorithm: str = 'HS256'
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    
    # System ID for JWT claims
    system_id: str = 'points-store'
    
    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_period: int = 60
    rate_limit_redemption: str = '5/minute'
    rate_limit_login: str = '10/minute'
    
    # CORS
    cors_origins: str = 'http://localhost:3000,http://localhost:8000'
    
    @property
    def cors_origins_list(self) -> List[str]:
        '''Convert CORS origins string to list.'''
        return [origin.strip() for origin in self.cors_origins.split(',')]
    
    class Config:
        env_file = '.env'
        env_file_encoding = 'utf-8'
        case_sensitive = False


settings = Settings()
