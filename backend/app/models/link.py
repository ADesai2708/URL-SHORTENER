from sqlalchemy import (
    Column, Integer, String, Text,
    DateTime, Boolean, ForeignKey
)
from sqlalchemy.sql import func

from app.database.connection import Base


class Link(Base):

    __tablename__ = "links"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    code = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    long_url = Column(Text, nullable=False)

    expires_at = Column(DateTime, nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime, server_default=func.now())