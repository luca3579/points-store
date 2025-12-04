'''
Redemption repository.
'''
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.models.redemption_record import RedemptionRecord


class RedemptionRepository(BaseRepository[RedemptionRecord]):
    '''Redemption repository.'''
    
    def __init__(self, db: AsyncSession):
        super().__init__(db, RedemptionRecord)
    
    async def get_by_idempotency_key(
        self,
        idempotency_key: str
    ) -> Optional[RedemptionRecord]:
        '''Get by idempotency key.'''
        result = await self.db.execute(
            select(RedemptionRecord)
            .where(RedemptionRecord.idempotency_key == idempotency_key)
        )
        return result.scalar_one_or_none()
    
    async def get_by_user(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = 20
    ) -> List[RedemptionRecord]:
        '''Get user redemptions.'''
        result = await self.db.execute(
            select(RedemptionRecord)
            .options(selectinload(RedemptionRecord.product))
            .where(RedemptionRecord.user_id == user_id)
            .order_by(RedemptionRecord.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def count_by_user(self, user_id: int) -> int:
        '''Count user redemptions.'''
        result = await self.db.execute(
            select(func.count())
            .select_from(RedemptionRecord)
            .where(RedemptionRecord.user_id == user_id)
        )
        return result.scalar_one()
    
    async def create_with_product(
        self,
        redemption: RedemptionRecord
    ) -> RedemptionRecord:
        '''Create redemption and load product.'''
        self.db.add(redemption)
        await self.db.flush()
        
        result = await self.db.execute(
            select(RedemptionRecord)
            .options(selectinload(RedemptionRecord.product))
            .where(RedemptionRecord.id == redemption.id)
        )
        return result.scalar_one()
