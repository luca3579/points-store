'''
Points Store - Main Application Entry Point.

A point redemption system with FastAPI backend.
'''
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import os

from app.core.config import settings
from app.core.database import init_db, close_db
from app.core.logging_config import setup_logging, get_logger
from app.routers import auth_router, users_router, products_router, redemptions_router
from app.utils.exceptions import AppException

# Setup logging
setup_logging()
logger = get_logger(__name__)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    '''Application lifespan handler.'''
    # Startup
    logger.info('Starting Points Store application...')
    await init_db()
    logger.info('Database initialized')
    
    yield
    
    # Shutdown
    logger.info('Shutting down...')
    await close_db()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description='''
    ## 點數兌換商店 API
        
    ### 功能
    -  **認證**: 用戶註冊、登入、Token 刷新
    -  **用戶**: 個人資料、點數查詢、儲值
    -  **商品**: 商品列表、詳情、搜尋
    -  **兌換**: 點數兌換商品、兌換紀錄
    -  **商家**: 商品管理、上下架
    
    - JWT Access Token + Refresh Token
    - RBAC 角色權限控制
    - Rate Limiting
    ''',
    version=settings.app_version,
    lifespan=lifespan,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url
)

# Add rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


# Custom exception handler
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    '''Handle application-specific exceptions.'''
    logger.warning(f'AppException: {exc.error} - {exc.message}')
    return JSONResponse(
        status_code=exc.status_code,
        content={
            'error': exc.error,
            'message': exc.message
        }
    )


# General exception handler
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    '''Handle unexpected exceptions.'''
    logger.error(f'Unexpected error: {exc}', exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            'error': 'INTERNAL_ERROR',
            'message': '系統發生錯誤，請稍後再試'
        }
    )


# Include routers with /api prefix
app.include_router(auth_router, prefix='/api')
app.include_router(users_router, prefix='/api')
app.include_router(products_router, prefix='/api')
app.include_router(redemptions_router, prefix='/api')





# Mount static files for frontend (if exists)
frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend')
if os.path.exists(frontend_path):
    app.mount('/', StaticFiles(directory=frontend_path, html=True), name='frontend')


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(
        'app.main:app',
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
