"""
User database models
"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from app.core.database import Base


class User(Base):
    """User model"""

    __tablename__ = "users"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    license_type = Column(String(50), nullable=False)  # monthly, yearly, lifetime, agency
    license_key = Column(String(100), unique=True, nullable=False, index=True)
    license_expires_at = Column(DateTime, nullable=True)
    device_id = Column(String(255), nullable=True)
    device_name = Column(String(255), nullable=True)
    activation_count = Column(Integer, default=1)
    max_activations = Column(Integer, default=2)
    status = Column(String(50), default="active")  # active, expired, suspended, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<User {self.email}>"
