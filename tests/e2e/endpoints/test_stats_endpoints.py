"""E2E tests for /links/search and /links/{alias}/stats endpoints."""

import datetime
from unittest.mock import AsyncMock

from httpx import AsyncClient

from shortener.domain.links.schemas import Link


_NOW = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)


async def test_search_returns_links(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    test_link: Link,
) -> None:
    mock_link_repo.get_by_filters.return_value = [test_link]

    resp = await client.get('/links/search', params={'only_expired': False})
    assert resp.status_code == 200
    data = resp.json()
    assert 'links' in data
    assert len(data['links']) == 1


async def test_search_empty(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
) -> None:
    mock_link_repo.get_by_filters.return_value = []

    resp = await client.get('/links/search', params={'only_expired': False})
    assert resp.status_code == 200
    assert resp.json()['links'] == []


async def test_search_with_alias_filter(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    test_link: Link,
) -> None:
    mock_link_repo.get_by_filters.return_value = [test_link]

    resp = await client.get(
        '/links/search',
        params={'alias': 'abc12345', 'only_expired': False},
    )
    assert resp.status_code == 200
    assert len(resp.json()['links']) == 1


async def test_stats_returns_link(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    test_link: Link,
) -> None:
    mock_link_repo.get_by_filters.return_value = [test_link]

    resp = await client.get(f'/links/{test_link.alias}/stats')
    assert resp.status_code == 200
    data = resp.json()
    assert len(data['links']) == 1
    assert data['links'][0]['click_count'] == test_link.click_count


async def test_stats_not_found(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
) -> None:
    mock_link_repo.get_by_filters.return_value = []

    resp = await client.get('/links/missing/stats')
    assert resp.status_code == 200
    assert resp.json()['links'] == []
