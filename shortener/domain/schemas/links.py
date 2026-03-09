# flake8: noqa: WPS116
import datetime
from typing import Optional

from fastapi import Query
from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
)

from shortener.domain.auth.schemas import User
from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
    LinkUpdate,
)
from shortener.domain.links.utils import generate_biz_expires_at
from shortener.settings import settings


class LinkCreateRequest(BaseModel):
    alias: Optional[str] = Field(
        default=None,
        description='Alias для ссылки',
        examples=['pretty_link'],
    )
    url: str = Field(
        description='Кодируемый URL для сокращателя ссылок',
        examples=['https://google.com'],
    )
    expires_at: Optional[datetime.datetime] = Field(
        description='Время прекращения действия ссылки',
        default_factory=lambda: datetime.datetime.now()
        + datetime.timedelta(days=settings.biz.default_expires_days),
    )

    @field_validator('expires_at', mode='after')
    def validate_expires_at(cls, expires_at: datetime.datetime) -> datetime.datetime:
        max_limit = generate_biz_expires_at()
        if expires_at > max_limit:
            expires_at = max_limit
        return expires_at

    def to_entity(self, user: Optional[User] = None) -> LinkCreate:
        user_id = user.id if user else None
        if not self.alias:
            raise ValueError('Alias has not set')
        return LinkCreate(
            alias=self.alias,
            url=self.url,
            expires_at=self.expires_at or generate_biz_expires_at(),
            user_id=user_id,
        )


class ShortenUrlUpdateRequest(BaseModel):
    new_expires_at: datetime.datetime | None = None
    new_url: str | None = None
    new_alias: str | None = None

    def to_entity(self) -> LinkUpdate:
        return LinkUpdate(
            url=self.new_url,
            alias=self.new_alias,
            expires_at=self.new_expires_at,
        )


class ShortenResponse(BaseModel):
    alias: str
    url: str
    expires_at: datetime.datetime | None


class ShortenLinksResponse(BaseModel):
    links: list[Link]


class LinkFilter(BaseModel):
    url: str | None = Query(
        default=None,
        description='Точное совпадение оригинального URL',
    )
    alias: str | None = Query(
        default=None,
        description='Точное совпадение alias',
    )
    url__endswith: str | None = Query(
        default=None,
        description='URL заканчивается на суффикс',
    )
    url__contains: str | None = Query(
        default=None,
        description='URL содержит',
    )
    expires_at__lte: datetime.datetime | None = Query(
        default=None,
        description='expires_at <= значения',
    )
    expires_at__gte: datetime.datetime | None = Query(
        default=None,
        description='expires_at >= значения',
    )
    created_at__lte: datetime.datetime | None = Query(
        default=None,
        description='created_at <= значения',
    )
    created_at__gte: datetime.datetime | None = Query(
        default=None,
        description='created_at >= значения',
    )
    click_count__gte: int | None = Query(
        default=None,
        ge=0,
        description='click_count >= значения',
    )
    click_count__lte: int | None = Query(
        default=None,
        ge=0,
        description='click_count <= значения',
    )
    only_expired: bool = Query(
        default=True,
        description='Только истёкшие ссылки',
    )
    limit: int = Query(
        default=10,
        ge=1,
        le=100,
    )
    offset: int = Query(
        default=0,
        ge=0,
    )

    @field_validator('url__contains', 'url__endswith', mode='after')
    @classmethod
    def validate_min_length(cls, value: str | None) -> str | None:
        if value is not None and len(value) < 3:
            raise ValueError('Строка должна содержать как минимум 3 символа')
        return value

    @model_validator(mode='after')
    def validate_only_expired(self) -> 'LinkFilter':
        if self.only_expired:
            self.expires_at__lte = datetime.datetime.now()
        return self
