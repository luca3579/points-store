'''
Custom exception classes for the application.
'''
from fastapi import status


class AppException(Exception):
    '''Base application exception.'''
    
    def __init__(
        self,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error: str = 'INTERNAL_ERROR',
        message: str = 'Internal server error'
    ):
        self.status_code = status_code
        self.error = error
        self.message = message
        super().__init__(message)


class NotFoundException(AppException):
    '''Resource not found exception.'''
    
    def __init__(
        self,
        message: str = 'Resource not found',
        error: str = 'NOT_FOUND'
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error=error,
            message=message
        )


class UnauthorizedException(AppException):
    '''Unauthorized access exception.'''
    
    def __init__(
        self,
        message: str = 'Unauthorized',
        error: str = 'UNAUTHORIZED'
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error=error,
            message=message
        )


class ForbiddenException(AppException):
    '''Forbidden access exception.'''
    
    def __init__(
        self,
        message: str = 'Forbidden',
        error: str = 'FORBIDDEN'
    ):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error=error,
            message=message
        )


class ValidationException(AppException):
    '''Validation error exception.'''
    
    def __init__(
        self,
        message: str = 'Validation failed',
        error: str = 'VALIDATION_ERROR'
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error=error,
            message=message
        )


class ConflictException(AppException):
    '''Resource conflict exception.'''
    
    def __init__(
        self,
        message: str = 'Resource conflict',
        error: str = 'CONFLICT'
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error=error,
            message=message
        )


class InsufficientPointsException(AppException):
    '''Insufficient points exception.'''
    
    def __init__(
        self,
        message: str = 'Insufficient points'
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error='INSUFFICIENT_POINTS',
            message=message
        )


class OutOfStockException(AppException):
    '''Product out of stock exception.'''
    
    def __init__(
        self,
        message: str = 'Product out of stock'
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error='OUT_OF_STOCK',
            message=message
        )


class ProductUnavailableException(AppException):
    '''Product unavailable exception.'''
    
    def __init__(
        self,
        message: str = 'Product is unavailable'
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error='PRODUCT_UNAVAILABLE',
            message=message
        )


class DuplicateRedemptionException(AppException):
    '''Duplicate redemption exception.'''
    
    def __init__(
        self,
        message: str = 'Duplicate redemption request'
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error='DUPLICATE_REDEMPTION',
            message=message
        )
