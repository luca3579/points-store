'''
Product schemas.
'''
from typing import Optional
from pydantic import BaseModel, Field

from app.models.product import ProductStatus


class MerchantInfo(BaseModel):
    '''Merchant info.'''
    id: int
    name: str


class ProductCreate(BaseModel):
    '''Product create request.'''
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    points_required: int = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    image_url: Optional[str] = None


class ProductUpdate(BaseModel):
    '''Product update request.'''
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    points_required: Optional[int] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = None


class ProductStatusUpdate(BaseModel):
    '''Product status update request.'''
    status: ProductStatus


class ProductResponse(BaseModel):
    '''Product response.'''
    id: int
    name: str
    description: Optional[str]
    points_required: int
    stock: int
    image_url: Optional[str]
    status: str
    merchant: Optional[MerchantInfo]
    created_at: str
    updated_at: Optional[str]
    
    class Config:
        from_attributes = True
