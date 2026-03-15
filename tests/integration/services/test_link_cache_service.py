import datetime

import pytest

from shortener.domain.links.schemas import Link
from shortener.services.link_cache import LinkCacheService
from tests.fixtures.link import LinkFx


@pytest.fixture
def link() -> Link:
    expires_time = datetime.datetime.now(tz=datetime.timezone.utc) + datetime.timedelta(
        days=7
    )
    return LinkFx(
        expires_at=expires_time,
    ).to_model()


async def test_cache_hit(
    link_cache_service: LinkCacheService,
    existing_link: Link,
) -> None:
    await link_cache_service.set_link(existing_link)
    result = await link_cache_service.get_url(existing_link.alias)
    assert result == existing_link.url


async def test_cache_miss(
    link_cache_service: LinkCacheService,
) -> None:
    result = await link_cache_service.get_url('abc123')
    assert result is None


async def test_set_caches_with_ttl(
    link_cache_service: LinkCacheService,
    link: Link,
) -> None:
    await link_cache_service.set_link(link)


async def test_invalidate_deletes_key(
    link_cache_service: LinkCacheService,
    existing_link: Link,
) -> None:
    await link_cache_service.set_link(existing_link)
    await link_cache_service.invalidate(existing_link.alias)
    obj = await link_cache_service.get_url(existing_link.alias)
    assert obj is None


def test_ttl_bounded_by_redis_config(
    link_cache_service: LinkCacheService,
    link: Link,
) -> None:
    ttl = link_cache_service._ttl(link)
    assert ttl <= link_cache_service._redis_ttl
    assert ttl > 0


def test_ttl_for_soon_expiring_link(
    link_cache_service: LinkCacheService,
) -> None:
    time_exp = datetime.datetime.now(tz=datetime.timezone.utc) + datetime.timedelta(
        seconds=60
    )
    soon_link = LinkFx(
        expires_at=time_exp,
    ).to_model()
    ttl = link_cache_service._ttl(soon_link)
    assert ttl <= 60
