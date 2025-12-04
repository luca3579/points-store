'''
User service.
'''
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.point_log import PointLog, PointLogType, PointLogReason
from app.models.topup_record import TopupRecord
from app.repositories.user_repository import UserRepository
from app.schemas.user import TopupRequest
from app.utils.exceptions import ValidationException
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class UserService:
    '''User service.'''
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
    
    async def get_points(self, user_id: int) -> int:
        '''Get user points balance.'''
        user = await self.user_repo.get_by_id(user_id)
        return user.points if user else 0
    
    async def topup(
        self,
        user_id: int,
        data: TopupRequest
    ) -> tuple[TopupRecord, int]:
        '''Top up user points.'''
        if data.amount <= 0:
            raise ValidationException(message='Amount must be positive')
        
        user = await self.user_repo.update_points(
            user_id,
            data.amount,
            for_update=True
        )
        
        topup_record = TopupRecord(
            user_id=user_id,
            amount=data.amount,
            description=f'Topup {data.amount} points'
        )
        topup_record = await self.user_repo.create_topup_record(topup_record)
        
        point_log = PointLog(
            user_id=user_id,
            type=PointLogType.INCOME,
            points=data.amount,
            reason=PointLogReason.TOPUP,
            reference_id=topup_record.id,
            description='Points topup'
        )
        await self.user_repo.create_point_log(point_log)
        
        await self.db.commit()
        
        logger.info(
            f'User {user_id} topped up {data.amount} points, '
            f'new balance: {user.points}'
        )
        
        return topup_record, user.points
    
    async def get_point_logs(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[list[PointLog], int]:
        '''Get user point logs.'''
        offset = (page - 1) * page_size
        logs = await self.user_repo.get_point_logs(
            user_id,
            offset=offset,
            limit=page_size
        )
        
        all_logs = await self.user_repo.get_point_logs(
            user_id,
            offset=0,
            limit=10000
        )
        total = len(all_logs)
        
        return logs, total
