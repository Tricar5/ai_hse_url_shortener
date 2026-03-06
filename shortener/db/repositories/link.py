import datetime
import logging

from sqlalchemy import (
    select,
    update,
)

from shortener.db.connections.base import Connector
from shortener.db.models.link import LinkModel
from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
)


logger = logging.getLogger(__name__)


class LinkRepository:
    def __init__(self, conn: Connector) -> None:
        self.session_factory = conn.session

    async def create(self, obj_in: LinkCreate) -> Link:
        async with self.session_factory() as db:
            db_obj = LinkModel(
                short_code=obj_in.short_code,
                original_url=obj_in.original_url,
                expires_at=obj_in.expires_at,
                click_count=0,
            )
            db.add(db_obj)
            await db.flush()
            await db.refresh(db_obj)
            result = Link.model_validate(db_obj)
        return result

    async def get_by_short_code(self, short_code: str) -> Link | None:
        async with self.session_factory() as db:
            stmt = select(LinkModel).where(LinkModel.short_code == short_code)
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
        if db_obj is None:
            return None
        return Link.model_validate(db_obj)

    async def get_by_original_url(self, original_url: str) -> Link | None:
        async with self.session_factory() as db:
            stmt = select(LinkModel).where(LinkModel.original_url == original_url)
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
        if db_obj is None:
            return None
        return Link.model_validate(db_obj)

    async def short_code_exists(self, short_code: str) -> bool:
        async with self.session_factory() as db:
            stmt = select(LinkModel.id).where(LinkModel.short_code == short_code)
            res = await db.execute(stmt)
            return res.scalar_one_or_none() is not None

    async def increment_click(self, short_code: str) -> None:
        async with self.session_factory() as db:
            stmt = (
                update(LinkModel)
                .where(LinkModel.short_code == short_code)
                .values(
                    click_count=LinkModel.click_count + 1,
                    last_used_at=datetime.datetime.now(tz=datetime.timezone.utc),
                )
            )
            await db.execute(stmt)

    async def update_original_url(self, short_code: str, original_url: str) -> Link | None:
        async with self.session_factory() as db:
            stmt = (
                update(LinkModel)
                .where(LinkModel.short_code == short_code)
                .values(original_url=original_url)
                .returning(LinkModel)
            )
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
        if db_obj is None:
            return None
        return Link.model_validate(db_obj)

    async def update_short_code(self, old_short_code: str, new_short_code: str) -> Link | None:
        async with self.session_factory() as db:
            stmt = (
                update(LinkModel)
                .where(LinkModel.short_code == old_short_code)
                .values(short_code=new_short_code)
                .returning(LinkModel)
            )
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
        if db_obj is None:
            return None
        return Link.model_validate(db_obj)

    async def delete(self, short_code: str) -> bool:
        async with self.session_factory() as db:
            stmt = select(LinkModel).where(LinkModel.short_code == short_code)
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
            if db_obj is None:
                return False
            await db.delete(db_obj)
        return True

    async def delete_expired(self) -> int:
        async with self.session_factory() as db:
            now = datetime.datetime.now(tz=datetime.timezone.utc)
            stmt = select(LinkModel).where(
                LinkModel.expires_at.isnot(None),
                LinkModel.expires_at <= now,
            )
            res = await db.execute(stmt)
            expired = res.scalars().all()
            count = len(expired)
            for obj in expired:
                await db.delete(obj)
        return count
