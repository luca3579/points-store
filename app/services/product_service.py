'''
Product service.
'''
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product, ProductStatus
from app.models.merchant import Merchant
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate, ProductStatusUpdate
from app.utils.exceptions import NotFoundException, ForbiddenException
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class ProductService:
    '''Product service.'''
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.product_repo = ProductRepository(db)
    
    async def create_product(
        self,
        merchant: Merchant,
        data: ProductCreate
    ) -> Product:
        '''Create a product.'''
        product = Product(
            merchant_id=merchant.id,
            name=data.name,
            description=data.description,
            points_required=data.points_required,
            stock=data.stock,
            image_url=data.image_url,
            status=ProductStatus.ACTIVE
        )
        
        product = await self.product_repo.create(product)
        await self.db.commit()
        
        logger.info(f'Product created: {product.id}, merchant: {merchant.id}')
        
        return product
    
    async def get_product(self, product_id: int) -> Product:
        '''Get product details.'''
        product = await self.product_repo.get_by_id_with_merchant(product_id)
        
        if not product:
            raise NotFoundException(message='Product not found')
        
        return product
    
    async def list_products(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        merchant_id: Optional[int] = None,
        sort_by: str = 'created_at',
        sort_order: str = 'desc'
    ) -> tuple[list[Product], int]:
        '''List products with filters.'''
        offset = (page - 1) * page_size
        
        products = await self.product_repo.get_active_products(
            offset=offset,
            limit=page_size,
            search=search,
            merchant_id=merchant_id,
            sort_by=sort_by,
            sort_order=sort_order
        )
        
        total = await self.product_repo.count_active_products(
            search=search,
            merchant_id=merchant_id
        )
        
        return products, total
    
    async def update_product(
        self,
        product_id: int,
        merchant: Merchant,
        data: ProductUpdate
    ) -> Product:
        '''Update a product.'''
        product = await self.product_repo.get_by_id(product_id)
        
        if not product:
            raise NotFoundException(message='Product not found')
        
        if product.merchant_id != merchant.id:
            raise ForbiddenException(message='Not authorized to modify this product')
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        
        await self.product_repo.update(product)
        await self.db.commit()
        
        logger.info(f'Product updated: {product_id}')
        
        return product
    
    async def update_product_status(
        self,
        product_id: int,
        merchant: Merchant,
        data: ProductStatusUpdate
    ) -> Product:
        '''Update product status.'''
        product = await self.product_repo.get_by_id(product_id)
        
        if not product:
            raise NotFoundException(message='Product not found')
        
        if product.merchant_id != merchant.id:
            raise ForbiddenException(message='Not authorized to modify this product')
        
        product = await self.product_repo.update_status(product_id, data.status)
        await self.db.commit()
        
        logger.info(f'Product {product_id} status updated to {data.status}')
        
        return product
    
    async def get_merchant_products(
        self,
        merchant: Merchant,
        include_inactive: bool = True,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[list[Product], int]:
        '''Get merchant's products.'''
        offset = (page - 1) * page_size
        
        products = await self.product_repo.get_by_merchant(
            merchant.id,
            include_inactive=include_inactive,
            offset=offset,
            limit=page_size
        )
        
        all_products = await self.product_repo.get_by_merchant(
            merchant.id,
            include_inactive=include_inactive,
            offset=0,
            limit=10000
        )
        total = len(all_products)
        
        return products, total
