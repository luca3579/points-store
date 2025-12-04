'''
Products router for product listing and management.
'''
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User, UserRole
from app.services.product_service import ProductService
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductStatusUpdate,
    ProductResponse
)
from app.schemas.common import SuccessResponse
from app.utils.response import success_response, paginated_response
from app.utils.dependencies import (
    get_current_user,
    get_current_user_optional,
    get_merchant_user
)

router = APIRouter(prefix='/products', tags=['products'])


@router.get(
    '',
    summary='商品列表',
    description='取得商品列表，支援搜尋、分頁與排序。'
)
async def list_products(
    page: int = Query(1, ge=1, description='頁碼'),
    page_size: int = Query(20, ge=1, le=100, description='每頁筆數'),
    search: Optional[str] = Query(None, description='搜尋關鍵字'),
    merchant_id: Optional[int] = Query(None, description='篩選店家'),
    sort_by: str = Query('created_at', description='排序欄位'),
    sort_order: str = Query('desc', regex='^(asc|desc)$', description='排序方向'),
    db: AsyncSession = Depends(get_db)
):
    '''List all active products with pagination and filtering.'''
    product_service = ProductService(db)
    products, total = await product_service.list_products(
        page=page,
        page_size=page_size,
        search=search,
        merchant_id=merchant_id,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    products_data = [
        {
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'points_required': p.points_required,
            'stock': p.stock,
            'image_url': p.image_url,
            'status': p.status.value,
            'merchant': {
                'id': p.merchant.id,
                'name': p.merchant.name
            } if p.merchant else None,
            'created_at': p.created_at.isoformat(),
            'updated_at': p.updated_at.isoformat() if p.updated_at else None
        }
        for p in products
    ]
    
    return paginated_response(
        data=products_data,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get(
    '/{product_id}',
    response_model=SuccessResponse[ProductResponse],
    summary='商品詳情',
    description='取得單一商品詳細資訊。'
)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    '''Get product details by ID.'''
    product_service = ProductService(db)
    product = await product_service.get_product(product_id)
    
    return success_response({
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'points_required': product.points_required,
        'stock': product.stock,
        'image_url': product.image_url,
        'status': product.status.value,
        'merchant': {
            'id': product.merchant.id,
            'name': product.merchant.name
        } if product.merchant else None,
        'created_at': product.created_at.isoformat(),
        'updated_at': product.updated_at.isoformat() if product.updated_at else None
    })


@router.post(
    '',
    response_model=SuccessResponse[ProductResponse],
    summary='新增商品',
    description='商家新增商品。需要商家權限。'
)
async def create_product(
    data: ProductCreate,
    current_user: User = Depends(get_merchant_user),
    db: AsyncSession = Depends(get_db)
):
    '''Create a new product (merchant only).'''
    product_service = ProductService(db)
    product = await product_service.create_product(
        current_user.merchant,
        data
    )
    
    return success_response({
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'points_required': product.points_required,
        'stock': product.stock,
        'image_url': product.image_url,
        'status': product.status.value,
        'merchant': {
            'id': current_user.merchant.id,
            'name': current_user.merchant.name
        },
        'created_at': product.created_at.isoformat(),
        'updated_at': product.updated_at.isoformat() if product.updated_at else None
    })


@router.put(
    '/{product_id}',
    response_model=SuccessResponse[ProductResponse],
    summary='更新商品',
    description='商家更新商品資訊。只能更新自己的商品。'
)
async def update_product(
    product_id: int,
    data: ProductUpdate,
    current_user: User = Depends(get_merchant_user),
    db: AsyncSession = Depends(get_db)
):
    '''Update a product (merchant only, own products).'''
    product_service = ProductService(db)
    product = await product_service.update_product(
        product_id,
        current_user.merchant,
        data
    )
    
    return success_response({
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'points_required': product.points_required,
        'stock': product.stock,
        'image_url': product.image_url,
        'status': product.status.value,
        'merchant': {
            'id': current_user.merchant.id,
            'name': current_user.merchant.name
        },
        'created_at': product.created_at.isoformat(),
        'updated_at': product.updated_at.isoformat() if product.updated_at else None
    })


@router.patch(
    '/{product_id}/status',
    response_model=SuccessResponse[ProductResponse],
    summary='更新商品狀態',
    description='商家更新商品上架/下架狀態。'
)
async def update_product_status(
    product_id: int,
    data: ProductStatusUpdate,
    current_user: User = Depends(get_merchant_user),
    db: AsyncSession = Depends(get_db)
):
    '''Update product status (activate/deactivate).'''
    product_service = ProductService(db)
    product = await product_service.update_product_status(
        product_id,
        current_user.merchant,
        data
    )
    
    return success_response({
        'id': product.id,
        'name': product.name,
        'description': product.description,
        'points_required': product.points_required,
        'stock': product.stock,
        'image_url': product.image_url,
        'status': product.status.value,
        'merchant': {
            'id': current_user.merchant.id,
            'name': current_user.merchant.name
        },
        'created_at': product.created_at.isoformat(),
        'updated_at': product.updated_at.isoformat() if product.updated_at else None
    })


@router.get(
    '/merchant/my-products',
    summary='我的商品列表',
    description='取得當前商家的所有商品（含已下架）。'
)
async def get_merchant_products(
    page: int = Query(1, ge=1, description='頁碼'),
    page_size: int = Query(20, ge=1, le=100, description='每頁筆數'),
    include_inactive: bool = Query(True, description='包含已下架商品'),
    current_user: User = Depends(get_merchant_user),
    db: AsyncSession = Depends(get_db)
):
    '''Get current merchant's products.'''
    product_service = ProductService(db)
    products, total = await product_service.get_merchant_products(
        current_user.merchant,
        include_inactive=include_inactive,
        page=page,
        page_size=page_size
    )
    
    products_data = [
        {
            'id': p.id,
            'name': p.name,
            'description': p.description,
            'points_required': p.points_required,
            'stock': p.stock,
            'image_url': p.image_url,
            'status': p.status.value,
            'created_at': p.created_at.isoformat(),
            'updated_at': p.updated_at.isoformat() if p.updated_at else None
        }
        for p in products
    ]
    
    return paginated_response(
        data=products_data,
        total=total,
        page=page,
        page_size=page_size
    )
