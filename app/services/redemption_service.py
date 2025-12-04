'''
Redemption service with atomic transaction.
'''
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.product import ProductStatus
from app.models.point_log import PointLog, PointLogType, PointLogReason
from app.models.redemption_record import RedemptionRecord, RedemptionStatus
from app.repositories.user_repository import UserRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.redemption_repository import RedemptionRepository
from app.schemas.redemption import RedemptionRequest
from app.utils.exceptions import (
    NotFoundException,
    InsufficientPointsException,
    OutOfStockException,
    ProductUnavailableException,
    DuplicateRedemptionException
)
from app.core.logging_config import get_logger

logger = get_logger(__name__)


class RedemptionService:
    '''Redemption service.'''
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.product_repo = ProductRepository(db)
        self.redemption_repo = RedemptionRepository(db)
    
    async def redeem(
        self,
        user: User,
        data: RedemptionRequest
    ) -> tuple[RedemptionRecord, int]:
        '''
        Redeem a product.
        
        This is an atomic transaction with pessimistic locking.
        '''
        # Check idempotency key
        if data.idempotency_key:
            existing = await self.redemption_repo.get_by_idempotency_key(
                data.idempotency_key
            )
            if existing:
                logger.warning(f'Duplicate redemption: {data.idempotency_key}')
                raise DuplicateRedemptionException()
        
        # Lock and validate product
        product = await self.product_repo.get_by_id_for_update(data.product_id)
        
        if not product:
            raise NotFoundException(message='Product not found')
        
        if product.status != ProductStatus.ACTIVE:
            raise ProductUnavailableException()
        
        total_cost = product.points_required * data.quantity
        
        if product.stock < data.quantity:
            raise OutOfStockException()
        
        # Lock and validate user points
        locked_user = await self.user_repo.update_points(
            user.id,
            0,
            for_update=True
        )
        
        if locked_user.points < total_cost:
            raise InsufficientPointsException(
                message=f'Insufficient points. Need {total_cost}, have {locked_user.points}'
            )
        
        # Atomic operations
        stock_updated = await self.product_repo.decrement_stock(
            data.product_id,
            data.quantity
        )
        
        if not stock_updated:
            raise OutOfStockException()
        
        await self.user_repo.update_points(
            user.id,
            -total_cost,
            for_update=False
        )
        
        redemption = RedemptionRecord(
            user_id=user.id,
            product_id=data.product_id,
            points_cost=total_cost,
            quantity=data.quantity,
            status=RedemptionStatus.SUCCESS,
            idempotency_key=data.idempotency_key
        )
        redemption = await self.redemption_repo.create_with_product(redemption)
        
        point_log = PointLog(
            user_id=user.id,
            type=PointLogType.SPEND,
            points=total_cost,
            reason=PointLogReason.REDEEM,
            reference_id=redemption.id,
            description=f'Redeemed: {product.name} x{data.quantity}'
        )
        await self.user_repo.create_point_log(point_log)
        
        await self.db.commit()
        
        # The user object is updated in place due to SQLAlchemy identity map
        remaining_points = locked_user.points
        
        logger.info(
            f'Redemption success: user={user.id}, product={product.id}, '
            f'quantity={data.quantity}, cost={total_cost}, '
            f'remaining={remaining_points}'
        )
        
        return redemption, remaining_points
    
    async def get_user_redemptions(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[list[RedemptionRecord], int]:
        '''Get user redemptions.'''
        offset = (page - 1) * page_size
        
        redemptions = await self.redemption_repo.get_by_user(
            user_id,
            offset=offset,
            limit=page_size
        )
        
        total = await self.redemption_repo.count_by_user(user_id)
        
        return redemptions, total
