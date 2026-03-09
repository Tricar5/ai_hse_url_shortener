# flake8: noqa: F821
import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    TIMESTAMP,
    BigInteger,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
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
    user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('users.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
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

    user: Mapped['UserModel | None'] = relationship(  # type: ignore
        'UserModel',
        back_populates='links',
    )
