'''Schemas module.'''
from app.schemas.common import SuccessResponse, ErrorResponse, PaginationParams, PaginatedResponse
from app.schemas.user import UserResponse, UserPointsResponse, TopupRequest, TopupResponse
from app.schemas.auth import RegisterRequest, LoginRequest, LoginResponse, TokenResponse
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.schemas.redemption import RedemptionRequest, RedemptionResponse
