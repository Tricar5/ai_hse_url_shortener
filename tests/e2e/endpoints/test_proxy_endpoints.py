"""E2E tests for link proxy (redirect) endpoint."""

import datetime
from unittest.mock import AsyncMock

from httpx import AsyncClient

from shortener.domain.links.schemas import Link


_NOW = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)


async def test_redirect_from_cache(
    client: AsyncClient,
    mock_redis: AsyncMock,
):
    mock_redis.get.return_value = 'https://cached.com'

    resp = await client.get('/links/abc123', follow_redirects=False)
    assert resp.status_code == 302
    assert resp.headers['location'] == 'https://cached.com'


async def test_redirect_from_db(
    client: AsyncClient,
    mock_redis: AsyncMock,
    mock_link_repo: AsyncMock,
    test_link: Link,
):
    mock_redis.get.return_value = None
    mock_link_repo.get_by_filters.return_value = [test_link]

    resp = await client.get(
        f'/links/{test_link.alias}',
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert resp.headers['location'] == test_link.url


async def test_redirect_not_found(
    client: AsyncClient,
    mock_redis: AsyncMock,
    mock_link_repo: AsyncMock,
):
    mock_redis.get.return_value = None
    mock_link_repo.get_by_filters.return_value = []

    resp = await client.get('/links/missing', follow_redirects=False)
    assert resp.status_code == 404


async def test_redirect_skip_cache(
    client: AsyncClient,
    mock_redis: AsyncMock,
    mock_link_repo: AsyncMock,
    test_link: Link,
):
    mock_redis.get.return_value = 'https://cached.com'
    mock_link_repo.get_by_filters.return_value = [test_link]

    resp = await client.get(
        f'/links/{test_link.alias}',
        headers={'x-use-cache': 'false'},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert resp.headers['location'] == test_link.url
    mock_redis.get.assert_not_called()
