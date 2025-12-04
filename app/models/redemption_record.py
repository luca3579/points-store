'''
Redemption record model.
'''
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship

from app.core.database import Base


class RedemptionStatus(str, Enum):
    '''Redemption status enum.'''
    SUCCESS = 'success'
    FAILED = 'failed'
    PENDING = 'pending'


class RedemptionRecord(Base):
    '''Redemption record model.'''
    __tablename__ = 'redemption_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    points_cost = Column(Integer, nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    status = Column(SQLEnum(RedemptionStatus), default=RedemptionStatus.PENDING, nullable=False)
    idempotency_key = Column(String(100), unique=True, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship('User', back_populates='redemption_records')
    product = relationship('Product', back_populates='redemption_records')
