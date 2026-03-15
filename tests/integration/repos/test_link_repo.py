"""Integration tests for LinkRepository — real DB."""

import datetime

import pytest

from shortener.db.repositories.link import LinkRepository
from shortener.db.repositories.user import UserRepository
from shortener.domain.auth.schemas import UserInsert
from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
)
from tests.fixtures.link import LinkFx
from tests.fixtures.user import UserFx


@pytest.fixture
async def owner(user_repo: UserRepository) -> int:
    fx = UserFx()
    user = await user_repo.create(
        obj_in=UserInsert(
            username=fx.username,
            hashed_password=fx.hashed_password,
        )
    )
    return user.id


@pytest.fixture
def link_fx(owner) -> LinkFx:
    return LinkFx(
        user_id=owner,
    )


async def test_create_link(
    link_repo: LinkRepository,
    link_fx: LinkFx,
) -> None:
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    result = await link_repo.create(obj_in=create)

    assert isinstance(result, Link)
    assert result.alias == link_fx.alias
    assert result.url == link_fx.url
    assert result.id is not None


async def test_get_by_alias(
    link_repo: LinkRepository,
    link_fx: LinkFx,
) -> None:
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    await link_repo.create(obj_in=create)

    fetched = await link_repo.get_by_alias(link_fx.alias)
    assert fetched is not None
    assert fetched.alias == link_fx.alias
    assert fetched.url == link_fx.url


async def test_get_by_alias_not_found(
    link_repo: LinkRepository,
) -> None:
    result = await link_repo.get_by_alias('nonexistent_alias_xyz')
    assert result is None


async def test_get_by_alias_expired(
    link_repo: LinkRepository,
    link_fx: LinkFx,
) -> None:
    """Expired links should not be returned by get_by_alias."""
    expired_fx = LinkFx(
        user_id=link_fx.user_id,
        expires_at=datetime.datetime.now(tz=datetime.timezone.utc)
        - datetime.timedelta(days=1),  # noqa: W503
    )
    create = LinkCreate(
        alias=expired_fx.alias,
        url=expired_fx.url,
        expires_at=expired_fx.expires_at,
        user_id=expired_fx.user_id,
    )
    await link_repo.create(obj_in=create)

    fetched = await link_repo.get_by_alias(expired_fx.alias)
    assert fetched is None


async def test_get_by_filters(
    link_repo: LinkRepository,
    link_fx: LinkFx,
):
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    await link_repo.create(obj_in=create)

    results = await link_repo.get_by_filters(alias=link_fx.alias)
    assert len(results) >= 1
    assert results[0].alias == link_fx.alias


async def test_increment_click(
    link_repo: LinkRepository,
    link_fx: LinkFx,
):
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    created = await link_repo.create(obj_in=create)
    assert created.click_count == 0

    await link_repo.increment_click(link_fx.alias)

    fetched = await link_repo.get_by_alias(link_fx.alias)
    assert fetched is not None
    assert fetched.click_count == 1


async def test_remove_by_alias(
    link_repo: LinkRepository,
    link_fx: LinkFx,
) -> None:
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    await link_repo.create(obj_in=create)

    removed = await link_repo.remove_by_alias(link_fx.alias)
    assert removed is True

    # After soft delete, get_by_alias should return None
    fetched = await link_repo.get_by_alias(link_fx.alias)
    assert fetched is None


async def test_remove_by_alias_not_found(
    link_repo: LinkRepository,
) -> None:
    result = await link_repo.remove_by_alias('nonexistent_xyz')
    assert result is False


async def test_update_link(
    link_repo: LinkRepository,
    link_fx: LinkFx,
) -> None:
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    created = await link_repo.create(obj_in=create)

    updated = await link_repo.update(
        obj_id=created.id,
        obj_in={'url': 'https://updated-url.com'},
    )
    assert updated.url == 'https://updated-url.com'
    assert updated.alias == link_fx.alias


async def test_get_link_by_id(
    link_repo: LinkRepository,
    link_fx: LinkFx,
) -> None:
    create = LinkCreate(
        alias=link_fx.alias,
        url=link_fx.url,
        expires_at=link_fx.expires_at,
        user_id=link_fx.user_id,
    )
    created = await link_repo.create(obj_in=create)

    fetched = await link_repo.get(created.id)
    assert fetched is not None
    assert fetched.id == created.id


async def test_get_link_by_id_not_found(link_repo: LinkRepository):
    result = await link_repo.get(99999)
    assert result is None
