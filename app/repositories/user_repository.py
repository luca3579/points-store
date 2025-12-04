'''
User repository.
'''
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.repositories.base import BaseRepository
from app.models.user import User
from app.models.merchant import Merchant
from app.models.point_log import PointLog
from app.models.topup_record import TopupRecord


class UserRepository(BaseRepository[User]):
    '''User repository.'''
    
    def __init__(self, db: AsyncSession):
        super().__init__(db, User)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        '''Get user by email.'''
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def get_with_merchant(self, user_id: int) -> Optional[User]:
        '''Get user with merchant data.'''
        result = await self.db.execute(
            select(User)
            .options(selectinload(User.merchant))
            .where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def update_points(
        self,
        user_id: int,
        amount: int,
        for_update: bool = False
    ) -> User:
        '''Update user points with optional pessimistic lock.'''
        query = select(User).where(User.id == user_id)
        
        if for_update:
            query = query.with_for_update()
        
        result = await self.db.execute(query)
        user = result.scalar_one()
        user.points += amount
        await self.db.flush()
        return user
    
    async def get_point_logs(
        self,
        user_id: int,
        offset: int = 0,
        limit: int = 20
    ) -> List[PointLog]:
        '''Get user point logs.'''
        result = await self.db.execute(
            select(PointLog)
            .where(PointLog.user_id == user_id)
            .order_by(PointLog.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def create_point_log(self, point_log: PointLog) -> PointLog:
        '''Create a point log.'''
        self.db.add(point_log)
        await self.db.flush()
        await self.db.refresh(point_log)
        return point_log
    
    async def create_topup_record(self, topup_record: TopupRecord) -> TopupRecord:
        '''Create a topup record.'''
        self.db.add(topup_record)
        await self.db.flush()
        await self.db.refresh(topup_record)
        return topup_record
    
    async def create_merchant(self, merchant: Merchant) -> Merchant:
        '''Create a merchant.'''
        self.db.add(merchant)
        await self.db.flush()
        await self.db.refresh(merchant)
        return merchant
    
    async def get_merchant_by_user_id(self, user_id: int) -> Optional[Merchant]:
        '''Get merchant by user ID.'''
        result = await self.db.execute(
            select(Merchant).where(Merchant.user_id == user_id)
        )
        return result.scalar_one_or_none()
