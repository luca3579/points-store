'''
Users router for user profile and points operations.
'''
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.services.user_service import UserService
from app.schemas.user import (
    UserResponse,
    UserPointsResponse,
    TopupRequest,
    TopupResponse,
    PointLogResponse
)
from app.schemas.common import SuccessResponse
from app.utils.response import success_response, paginated_response
from app.utils.dependencies import get_current_user

router = APIRouter(prefix='/users', tags=['users'])


@router.get(
    '/me',
    response_model=SuccessResponse[UserResponse],
    summary='取得當前用戶資料',
    description='取得當前登入用戶的個人資料。'
)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    '''Get current user's profile.'''
    return success_response({
        'id': current_user.id,
        'name': current_user.name,
        'email': current_user.email,
        'points': current_user.points,
        'role': current_user.role.value,
        'created_at': current_user.created_at.isoformat()
    })


@router.get(
    '/me/points',
    response_model=SuccessResponse[UserPointsResponse],
    summary='查詢點數餘額',
    description='查詢當前用戶的點數餘額。'
)
async def get_points_balance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    '''Get current user's points balance.'''
    user_service = UserService(db)
    points = await user_service.get_points(current_user.id)
    
    return success_response({
        'user_id': current_user.id,
        'points': points
    })


@router.post(
    '/me/topup',
    response_model=SuccessResponse[TopupResponse],
    summary='儲值點數',
    description='為當前用戶儲值點數。'
)
async def topup_points(
    data: TopupRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    '''Top up points for current user.'''
    user_service = UserService(db)
    topup_record, new_balance = await user_service.topup(
        current_user.id,
        data
    )
    
    return success_response({
        'id': topup_record.id,
        'user_id': topup_record.user_id,
        'amount': topup_record.amount,
        'new_balance': new_balance,
        'created_at': topup_record.created_at.isoformat()
    })


@router.get(
    '/me/point-logs',
    summary='查詢點數異動紀錄',
    description='查詢當前用戶的點數異動紀錄（收入/支出）。'
)
async def get_point_logs(
    page: int = Query(1, ge=1, description='頁碼'),
    page_size: int = Query(20, ge=1, le=100, description='每頁筆數'),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    '''Get point transaction logs for current user.'''
    user_service = UserService(db)
    logs, total = await user_service.get_point_logs(
        current_user.id,
        page=page,
        page_size=page_size
    )
    
    logs_data = [
        {
            'id': log.id,
            'type': log.type.value,
            'points': log.points,
            'reason': log.reason.value,
            'description': log.description,
            'created_at': log.created_at.isoformat()
        }
        for log in logs
    ]
    
    return paginated_response(
        data=logs_data,
        total=total,
        page=page,
        page_size=page_size
    )
