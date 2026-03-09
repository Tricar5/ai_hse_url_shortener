import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from shortener.db.models.link import LinkModel


class LinkCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    alias: str = Field(
        description='Alias для ссылки',
    )
    url: str = Field(
        description='Кодируемый URL для сокращателя ссылок',
    )
    expires_at: datetime.datetime = Field(
        description='Время прекращения действия ссылки',
    )
    user_id: int | None = None


class LinkUpdate(BaseModel):
    url: str | None = None
    alias: str | None = None
    expires_at: datetime.datetime | None = None


class Link(LinkCreate):
    id: int
    click_count: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

    def to_model(self) -> LinkModel:
        return LinkModel(**self.model_dump())
