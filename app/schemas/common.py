'''
Common schemas.
'''
from typing import Generic, TypeVar, Optional, List
from pydantic import BaseModel

T = TypeVar('T')


class SuccessResponse(BaseModel, Generic[T]):
    '''Success response format.'''
    success: bool = True
    data: T


class ErrorResponse(BaseModel):
    '''Error response format.'''
    error: str
    message: str


class PaginationParams(BaseModel):
    '''Pagination parameters.'''
    page: int = 1
    page_size: int = 20


class PaginatedResponse(BaseModel, Generic[T]):
    '''Paginated response format.'''
    success: bool = True
    data: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int
