'''
Redemption schemas.
'''
from typing import Optional
from pydantic import BaseModel, Field


class ProductInfo(BaseModel):
    '''Product info in redemption.'''
    id: int
    name: str
    image_url: Optional[str]


class RedemptionRequest(BaseModel):
    '''Redemption request.'''
    product_id: int
    quantity: int = Field(1, ge=1, le=10)
    idempotency_key: Optional[str] = None


class RedemptionResponse(BaseModel):
    '''Redemption response.'''
    id: int
    user_id: int
    product: ProductInfo
    points_cost: int
    quantity: int
    status: str
    remaining_points: int
    created_at: str
