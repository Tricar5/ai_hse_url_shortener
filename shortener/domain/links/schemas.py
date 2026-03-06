import datetime

from pydantic import (
    BaseModel,
    HttpUrl,
)


class LinkCreate(BaseModel):
    short_code: str
    original_url: str
    expires_at: datetime.datetime | None = None


class LinkUpdate(BaseModel):
    original_url: str | None = None
    short_code: str | None = None


class Link(BaseModel):
    model_config = {'from_attributes': True}

    id: int
    short_code: str
    original_url: str
    click_count: int
    created_at: datetime.datetime
    last_used_at: datetime.datetime | None
    expires_at: datetime.datetime | None
