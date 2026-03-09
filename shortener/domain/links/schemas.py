import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from shortener.db.models.link import LinkModel
from shortener.settings import settings


class LinkCreate(BaseModel):
    alias: str = Field(
        description='Alias для ссылки',
        examples=['pretty_link'],
    )
    url: str = Field(
        description='Кодируемый URL для сокращателя ссылок',
        examples=['https://google.com'],
    )
    expires_at: datetime.datetime = Field(
        description='Время прекращения действия ссылки',
        default_factory=lambda: datetime.datetime.now()
        + datetime.timedelta(days=settings.biz.default_expires_days),
    )
    user_id: int | None = Field(
        default=None,
        description='ID пользователя, создавшего ссылку',
    )


class LinkUpdate(BaseModel):
    url: str | None = None
    alias: str | None = None
    expires_at: datetime.datetime | None = None


class Link(LinkCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    click_count: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    def to_model(self) -> LinkModel:
        return LinkModel(**self.model_dump())
