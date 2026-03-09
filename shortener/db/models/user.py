from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from shortener.db.models.base import Base


if TYPE_CHECKING:
    from shortener.db.models.link import LinkModel


class UserModel(Base):
    __tablename__ = 'users'

    username: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
        index=True,
    )
    hashed_password: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    links: Mapped[list['LinkModel']] = relationship(
        'LinkModel',
        back_populates='user',
    )
