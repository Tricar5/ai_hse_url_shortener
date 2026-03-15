import datetime
from dataclasses import (
    asdict,
    dataclass,
    field,
)

from shortener.domain.auth.schemas import (
    User,
    UserCreate,
    UserInsert,
)
from tests.fixtures.faker import faker


@dataclass
class UserFx:
    id: int = field(default_factory=lambda: faker.pyint(1, 100))
    username: str = field(
        default_factory=lambda: faker.user_name()[:64],
    )
    password: str = field(
        default_factory=lambda: faker.password(length=10),
    )
    hashed_password: str = field(
        default_factory=lambda: f'{faker.hexify("?" * 32)}${faker.hexify("?" * 64)}',
    )
    created_at: datetime.datetime = field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = field(default_factory=datetime.datetime.now)

    def to_model(self) -> User:
        return User(**asdict(self))

    def to_create_model(self) -> UserCreate:
        return UserCreate(**asdict(self))

    def to_insert_model(self) -> UserInsert:
        return UserInsert(**asdict(self))
