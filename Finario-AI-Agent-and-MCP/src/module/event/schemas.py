from pydantic import BaseModel
import datetime


class EventModel(BaseModel):
    id: int
    name: str
    description: str | None = None
    tags: list[str] | None = None  # List of tags
    date: datetime.datetime
    period: str = "one-time"  # e.g., 'one-time', 'recurring'
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        orm_mode = True
