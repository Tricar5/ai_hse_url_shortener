from typing import Optional

from sqlalchemy import select

from shortener.db.models.user import UserModel
from shortener.db.repositories.base import BaseRepository
from shortener.domain.auth.schemas import (
    User,
    UserInsert,
)


class UserRepository(BaseRepository[UserModel, UserInsert, User]):
    model = UserModel
    input_schema = UserInsert
    schema = User

    async def get_by_username(self, username: str) -> Optional[User]:
        async with self.session_factory() as db:
            stmt = select(self.model).where(self.model.username == username)
            res = await db.execute(stmt)
            db_obj = res.scalar_one_or_none()
        if db_obj is None:
            return None
        return self.schema.model_validate(db_obj)
