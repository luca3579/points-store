'''
Product repository.
'''
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.models.product import Product, ProductStatus


class ProductRepository(BaseRepository[Product]):
    '''Product repository.'''
    
    def __init__(self, db: AsyncSession):
        super().__init__(db, Product)
    
    async def get_by_id_with_merchant(self, product_id: int) -> Optional[Product]:
        '''Get product with merchant data.'''
        result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.merchant))
            .where(Product.id == product_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_id_for_update(self, product_id: int) -> Optional[Product]:
        '''Get product with pessimistic lock.'''
        result = await self.db.execute(
            select(Product)
            .options(selectinload(Product.merchant))
            .where(Product.id == product_id)
            .with_for_update()
        )
        return result.scalar_one_or_none()
    
    async def get_active_products(
        self,
        offset: int = 0,
        limit: int = 20,
        search: Optional[str] = None,
        merchant_id: Optional[int] = None,
        sort_by: str = 'created_at',
        sort_order: str = 'desc'
    ) -> List[Product]:
        '''Get active products with filters.'''
        query = (
            select(Product)
            .options(selectinload(Product.merchant))
            .where(Product.status == ProductStatus.ACTIVE)
        )
        
        if search:
            query = query.where(
                or_(
                    Product.name.ilike(f'%{search}%'),
                    Product.description.ilike(f'%{search}%')
                )
            )
        
        if merchant_id:
            query = query.where(Product.merchant_id == merchant_id)
        
        sort_column = getattr(Product, sort_by, Product.created_at)
        if sort_order == 'desc':
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        
        query = query.offset(offset).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def count_active_products(
        self,
        search: Optional[str] = None,
        merchant_id: Optional[int] = None
    ) -> int:
        '''Count active products.'''
        query = (
            select(func.count())
            .select_from(Product)
            .where(Product.status == ProductStatus.ACTIVE)
        )
        
        if search:
            query = query.where(
                or_(
                    Product.name.ilike(f'%{search}%'),
                    Product.description.ilike(f'%{search}%')
                )
            )
        
        if merchant_id:
            query = query.where(Product.merchant_id == merchant_id)
        
        result = await self.db.execute(query)
        return result.scalar_one()
    
    async def get_by_merchant(
        self,
        merchant_id: int,
        include_inactive: bool = True,
        offset: int = 0,
        limit: int = 20
    ) -> List[Product]:
        '''Get products by merchant.'''
        query = select(Product).where(Product.merchant_id == merchant_id)
        
        if not include_inactive:
            query = query.where(Product.status == ProductStatus.ACTIVE)
        
        query = query.order_by(Product.created_at.desc()).offset(offset).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def decrement_stock(self, product_id: int, quantity: int) -> bool:
        '''Decrement product stock atomically.'''
        result = await self.db.execute(
            select(Product)
            .where(Product.id == product_id)
            .with_for_update()
        )
        product = result.scalar_one_or_none()
        
        if not product or product.stock < quantity:
            return False
        
        product.stock -= quantity
        await self.db.flush()
        return True
    
    async def update_status(
        self,
        product_id: int,
        status: ProductStatus
    ) -> Optional[Product]:
        '''Update product status.'''
        product = await self.get_by_id(product_id)
        if product:
            product.status = status
            await self.db.flush()
        return product
