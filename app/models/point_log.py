'''
Point log model.
'''
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship

from app.core.database import Base


class PointLogType(str, Enum):
    '''Point log type enum.'''
    INCOME = 'income'
    SPEND = 'spend'


class PointLogReason(str, Enum):
    '''Point log reason enum.'''
    TOPUP = 'topup'
    REDEEM = 'redeem'
    REFUND = 'refund'
    ADJUST = 'adjust'


class PointLog(Base):
    '''Point log model.'''
    __tablename__ = 'point_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    type = Column(SQLEnum(PointLogType), nullable=False)
    points = Column(Integer, nullable=False)
    reason = Column(SQLEnum(PointLogReason), nullable=False)
    reference_id = Column(Integer, nullable=True)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship('User', back_populates='point_logs')
