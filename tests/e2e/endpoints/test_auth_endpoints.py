"""E2E tests for /auth endpoints."""

from unittest.mock import AsyncMock

from httpx import AsyncClient

from shortener.domain.auth.schemas import User
from tests.fixtures.user import UserFx


async def test_register_success(
    client: AsyncClient,
    mock_user_repo: AsyncMock,
):
    fx = UserFx()
    mock_user_repo.get_by_username.return_value = None
    mock_user_repo.create.return_value = fx.to_model()

    resp = await client.post(
        '/auth/register',
        json={'username': fx.username, 'password': 'secret123'},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data['username'] == fx.username
    assert 'id' in data


async def test_register_duplicate_username(
    client: AsyncClient,
    mock_user_repo: AsyncMock,
    test_user: User,
):
    mock_user_repo.get_by_username.return_value = test_user

    resp = await client.post(
        '/auth/register',
        json={'username': test_user.username, 'password': 'secret123'},
    )
    assert resp.status_code == 409


async def test_register_short_username(client: AsyncClient):
    resp = await client.post(
        '/auth/register',
        json={'username': 'ab', 'password': 'secret123'},
    )
    assert resp.status_code == 400


async def test_register_short_password(client: AsyncClient):
    resp = await client.post(
        '/auth/register',
        json={'username': 'validuser', 'password': '12345'},
    )
    assert resp.status_code == 400


async def test_login_success(
    client: AsyncClient,
    mock_user_repo: AsyncMock,
    e2e_auth_service,
):
    password = 'secret123'
    hashed = e2e_auth_service._hash_password(password)
    fx = UserFx(hashed_password=hashed)
    mock_user_repo.get_by_username.return_value = fx.to_model()

    resp = await client.post(
        '/auth/login',
        json={'username': fx.username, 'password': password},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert 'access_token' in data
    assert data['token_type'] == 'bearer'


async def test_login_wrong_password(
    client: AsyncClient,
    mock_user_repo: AsyncMock,
    test_user: User,
):
    mock_user_repo.get_by_username.return_value = test_user

    resp = await client.post(
        '/auth/login',
        json={'username': test_user.username, 'password': 'wrongpass'},
    )
    assert resp.status_code == 401


async def test_login_unknown_user(
    client: AsyncClient,
    mock_user_repo: AsyncMock,
):
    mock_user_repo.get_by_username.return_value = None

    resp = await client.post(
        '/auth/login',
        json={'username': 'nobody', 'password': 'password'},
    )
    assert resp.status_code == 401
