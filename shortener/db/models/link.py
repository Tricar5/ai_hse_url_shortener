import datetime

from sqlalchemy import (
    TIMESTAMP,
    BigInteger,
    String,
    Text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
)

from shortener.db.models.base import Base
from shortener.settings import settings


class LinkModel(Base):
    __tablename__ = 'links'

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )
    alias: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        index=True,
    )
    url: Mapped[str] = mapped_column(
        Text,
        index=True,
        nullable=False,
    )
    click_count: Mapped[int] = mapped_column(
        BigInteger,
        default=0,
        nullable=False,
    )
    expires_at: Mapped[datetime.datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=True,
        index=True,
        insert_default=datetime.datetime.now()
        + datetime.timedelta(days=settings.biz.default_expires_days),
    )
