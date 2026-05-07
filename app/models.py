from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Column, JSON
from sqlmodel import Field, SQLModel


class Card(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    title: Optional[str] = None
    social_media: dict = Field(default_factory=dict, sa_column=Column(JSON))
    notes: str = ""
    image_path: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
