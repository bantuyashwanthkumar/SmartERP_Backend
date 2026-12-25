from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import object_session
from sqlalchemy.sql import func
from app.db.session import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="SALES_USER")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


def user_display_name(record, user_id):
    """Resolve a plain user id column on `record` to the user's full name."""
    session = object_session(record)
    if session is None or user_id is None:
        return None
    user = session.get(User, user_id)
    return user.full_name if user else None
