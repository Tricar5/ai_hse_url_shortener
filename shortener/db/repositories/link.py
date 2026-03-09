import datetime
import logging
from typing import Optional

from sqlalchemy import (
    delete,
    select,
    update,
)

from shortener.db.models.link import LinkModel
from shortener.db.repositories.base import BaseRepository
from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
)


logger = logging.getLogger(__name__)


class LinkRepository(BaseRepository[LinkModel, LinkCreate, Link]):
    model = LinkModel
    input_schema = LinkCreate
    schema = Link

    async def get_by_alias(self, alias: str) -> Optional[Link]:
        async with self.session_factory() as db:
            stmt = select(self.model).where(
                self.model.alias == alias, self.model.expires_at > datetime.datetime.now()
            )
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
        if db_obj is None:
            return None
        return self.schema.model_validate(db_obj)

    async def remove_by_alias(self, alias: str) -> bool:
        async with self.session_factory() as db:
            stmt = (
                update(self.model)
                .values({'expires_at': datetime.datetime.now()})
                .where(
                    self.model.alias == alias,
                    self.model.expires_at > datetime.datetime.now(),
                )
                .returning(self.model.id)
            )
            res = await db.execute(stmt)
            return res.scalar_one_or_none() is not None

    async def increment_click(self, alias: str) -> None:
        async with self.session_factory() as db:
            stmt = (
                update(self.model)
                .where(
                    self.model.alias == alias,
                    self.model.expires_at >= datetime.datetime.now(),
                )
                .values(
                    click_count=self.model.click_count + 1,
                )
            )
            await db.execute(stmt)
