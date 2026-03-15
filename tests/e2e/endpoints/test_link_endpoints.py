# flake8: noqa: WPS211
import datetime
from unittest.mock import AsyncMock

from httpx import AsyncClient

from shortener.domain.auth.schemas import User
from shortener.domain.links.schemas import Link


_NOW = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)


async def test_shorten_anonymous(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    test_link: Link,
):
    mock_link_repo.get_by_alias.return_value = None
    mock_link_repo.get_by_filters.return_value = []
    mock_link_repo.create.return_value = test_link

    resp = await client.post(
        '/links/shorten',
        json={'url': 'https://example.com'},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert 'alias' in data
    assert 'url' in data


async def test_shorten_authenticated(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
    test_link: Link,
):
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_filters.return_value = []
    mock_link_repo.create.return_value = test_link

    resp = await client.post(
        '/links/shorten',
        json={'url': 'https://example.com', 'alias': 'myalias'},
        headers=auth_headers,
    )
    assert resp.status_code == 201


async def test_shorten_missing_url(client: AsyncClient):
    resp = await client.post('/links/shorten', json={})
    assert resp.status_code == 400


async def test_delete_own_link(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
    test_link: Link,
):
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_alias.return_value = test_link

    resp = await client.delete(
        f'/links/{test_link.alias}',
        headers=auth_headers,
    )
    assert resp.status_code == 204


async def test_delete_unauthorized(client: AsyncClient):
    resp = await client.delete('/links/abc12345')
    assert resp.status_code == 401


async def test_delete_not_found(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
):
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_alias.return_value = None

    resp = await client.delete(
        '/links/nonexistent',
        headers=auth_headers,
    )
    assert resp.status_code == 404


async def test_update_link(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
    test_link: Link,
):
    updated = test_link.model_copy(update={'url': 'https://new.com'})
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_alias.return_value = test_link
    mock_link_repo.update.return_value = updated

    resp = await client.put(
        f'/links/{test_link.alias}',
        json={'new_url': 'https://new.com'},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data['url'] == 'https://new.com'


async def test_update_unauthorized(client: AsyncClient):
    resp = await client.put(
        '/links/abc12345',
        json={'new_url': 'https://new.com'},
    )
    assert resp.status_code == 401


async def test_shorten_empty_body(client: AsyncClient):
    resp = await client.post('/links/shorten', content=b'{}')
    assert resp.status_code == 400


async def test_update_not_found(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
):
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_alias.return_value = None

    resp = await client.put(
        '/links/nonexistent',
        json={'new_url': 'https://new.com'},
        headers=auth_headers,
    )
    assert resp.status_code == 404


async def test_delete_other_users_link(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
    test_link: Link,
):
    other_owner = test_link.model_copy(update={'user_id': 999})
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_alias.return_value = other_owner

    resp = await client.delete(
        f'/links/{test_link.alias}',
        headers=auth_headers,
    )
    assert resp.status_code == 403


async def test_update_other_users_link(
    client: AsyncClient,
    mock_link_repo: AsyncMock,
    mock_user_repo: AsyncMock,
    auth_headers: dict,
    test_user: User,
    test_link: Link,
):
    other_owner = test_link.model_copy(update={'user_id': 999})
    mock_user_repo.get_by_username.return_value = test_user
    mock_link_repo.get_by_alias.return_value = other_owner

    resp = await client.put(
        f'/links/{test_link.alias}',
        json={'new_url': 'https://evil.com'},
        headers=auth_headers,
    )
    assert resp.status_code == 403
