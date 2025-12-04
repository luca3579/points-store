'''
Redemptions router for point redemption operations.
'''
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.services.redemption_service import RedemptionService
from app.schemas.redemption import RedemptionRequest, RedemptionResponse
from app.schemas.common import SuccessResponse
from app.utils.response import success_response, paginated_response
from app.utils.dependencies import get_current_user

router = APIRouter(prefix='/redemptions', tags=['redemptions'])


@router.post(
    '',
    response_model=SuccessResponse[RedemptionResponse],
    summary='兌換商品',
    description='''
    使用點數兌換商品。
    
    此操作為原子性交易(透過悲觀鎖)，確保：

    
    全部成功或全部失敗，不會有資料不一致的情況，同時兌換一商品出現問題。

    '''
)
async def redeem_product(
    data: RedemptionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    '''Redeem points for a product.'''
    redemption_service = RedemptionService(db)
    redemption, remaining_points = await redemption_service.redeem(
        current_user,
        data
    )
    
    return success_response({
        'id': redemption.id,
        'user_id': redemption.user_id,
        'product': {
            'id': redemption.product.id,
            'name': redemption.product.name,
            'image_url': redemption.product.image_url
        },
        'points_cost': redemption.points_cost,
        'quantity': redemption.quantity,
        'status': redemption.status.value,
        'remaining_points': remaining_points,
        'created_at': redemption.created_at.isoformat()
    })


@router.get(
    '',
    summary='兌換紀錄',
    description='取得當前用戶的兌換紀錄。'
)
async def get_redemption_history(
    page: int = Query(1, ge=1, description='頁碼'),
    page_size: int = Query(20, ge=1, le=100, description='每頁筆數'),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    '''Get redemption history for current user.'''
    redemption_service = RedemptionService(db)
    redemptions, total = await redemption_service.get_user_redemptions(
        current_user.id,
        page=page,
        page_size=page_size
    )
    
    redemptions_data = [
        {
            'id': r.id,
            'user_id': r.user_id,
            'product': {
                'id': r.product.id,
                'name': r.product.name,
                'image_url': r.product.image_url
            } if r.product else None,
            'points_cost': r.points_cost,
            'quantity': r.quantity,
            'status': r.status.value,
            'created_at': r.created_at.isoformat()
        }
        for r in redemptions
    ]
    
    return paginated_response(
        data=redemptions_data,
        total=total,
        page=page,
        page_size=page_size
    )
