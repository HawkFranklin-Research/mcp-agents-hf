from sqlalchemy import Column, Integer, String, DateTime
from src.module.db.db import Base
import datetime


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False, index=True)
    description = Column(String, nullable=True)
    tags = Column(String, nullable=True)  # JSON string storing list of tags
    date = Column(
        DateTime, default=datetime.datetime.now(datetime.timezone.utc), nullable=False
    )
    period = Column(
        String, nullable=False, default="one-time"
    )  # e.g., 'one-time', 'recurring'
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    updated_at = Column(
        DateTime,
        default=datetime.datetime.now(datetime.timezone.utc),
        onupdate=datetime.datetime.now(datetime.timezone.utc),
    )
