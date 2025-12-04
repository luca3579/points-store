'''
Response utility functions.
'''
from math import ceil
from typing import Any, List, TypeVar

T = TypeVar('T')


def success_response(data: Any) -> dict:
    '''Create a success response.'''
    return {
        'success': True,
        'data': data
    }


def error_response(error: str, message: str) -> dict:
    '''Create an error response.'''
    return {
        'error': error,
        'message': message
    }


def paginated_response(
    data: List[Any],
    total: int,
    page: int,
    page_size: int
) -> dict:
    '''Create a paginated response.'''
    return {
        'success': True,
        'data': data,
        'total': total,
        'page': page,
        'page_size': page_size,
        'total_pages': ceil(total / page_size) if page_size > 0 else 0
    }
