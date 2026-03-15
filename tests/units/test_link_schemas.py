import datetime

import pytest
from pydantic import ValidationError

from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
    LinkUpdate,
)
from tests.fixtures.link import LinkFx


_NOW = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)


@pytest.fixture
def link_create() -> LinkCreate:
    return LinkCreate(
        alias='myalias',
        url='https://example.com',
        expires_at=_NOW + datetime.timedelta(days=3),
    )


@pytest.fixture
def link_fx() -> LinkFx:
    return LinkFx()


@pytest.fixture
def link_entity(link_fx) -> Link:
    return link_fx.to_model()


@pytest.fixture
def link_update() -> LinkUpdate:
    return LinkUpdate(url='https://new-url.com')


def test_valid_creation(link_create: LinkCreate):
    assert link_create.alias == 'myalias'
    assert link_create.url == 'https://example.com'
    assert link_create.user_id is None


def test_with_user_id() -> None:
    lc = LinkCreate(
        alias='a',
        url='https://x.com',
        expires_at=_NOW,
        user_id=42,
    )
    assert lc.user_id == 42


def test_missing_required_fields() -> None:
    with pytest.raises(ValidationError):
        LinkCreate()  # type: ignore[call-arg]


def test_partial_update(link_update: LinkUpdate) -> None:
    assert link_update.url == 'https://new-url.com'
    assert link_update.alias is None
    assert link_update.expires_at is None


def test_empty_update():
    lu = LinkUpdate()
    assert lu.url is None
    assert lu.alias is None


def test_full_update() -> None:
    lu = LinkUpdate(
        url='https://new.com',
        alias='newalias',
        expires_at=_NOW,
    )
    assert lu.url == 'https://new.com'
    assert lu.alias == 'newalias'


def test_to_model(link_entity: Link) -> None:
    model = link_entity.to_model()
    assert model.alias == link_entity.alias
    assert model.url == link_entity.url
    assert model.click_count == link_entity.click_count


def test_from_attributes(link_fx: LinkFx) -> None:
    from dataclasses import asdict

    link = Link.model_validate(asdict(link_fx))
    assert link.id == link_fx.id
