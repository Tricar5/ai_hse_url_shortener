import datetime
from dataclasses import (
    asdict,
    dataclass,
    field,
)
from typing import Optional

from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
)
from tests.fixtures.faker import faker


@dataclass
class LinkFx:
    id: int = field(default_factory=lambda: faker.pyint(1, 100))
    alias: str = field(default_factory=lambda: faker.pystr(min_chars=8, max_chars=8))
    url: str = field(default_factory=lambda: faker.url(schemes=['https']))
    expires_at: datetime.datetime = field(
        default_factory=lambda: datetime.datetime.now(tz=datetime.timezone.utc)
        + datetime.timedelta(days=1)  # noqa: W503
    )
    user_id: Optional[int] = field(
        default_factory=lambda: faker.random_element([None, 1]),
    )
    click_count: int = field(
        default_factory=lambda: faker.pyint(0, 100),
    )
    created_at: datetime.datetime = field(
        default_factory=lambda: datetime.datetime.now(tz=datetime.timezone.utc),
    )
    updated_at: datetime.datetime = field(
        default_factory=lambda: datetime.datetime.now(tz=datetime.timezone.utc),
    )

    def to_model(self) -> Link:
        return Link(**asdict(self))

    def to_create_model(self) -> LinkCreate:
        return LinkCreate(**asdict(self))
