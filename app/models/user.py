'''
User model.
'''
from datetime import datetime
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship

from app.core.database import Base


class UserRole(str, Enum):
    '''User role enum.'''
    USER = 'user'
    MERCHANT = 'merchant'


class User(Base):
    '''User model.'''
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.USER, nullable=False)
    points = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    merchant = relationship('Merchant', back_populates='user', uselist=False)
    point_logs = relationship('PointLog', back_populates='user')
    redemption_records = relationship('RedemptionRecord', back_populates='user')
    topup_records = relationship('TopupRecord', back_populates='user')
