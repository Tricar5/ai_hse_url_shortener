# flake8: noqa: WPS211
from typing import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from httpx import (
    ASGITransport,
    AsyncClient,
)

from shortener.adapters.cache import RedisCache
from shortener.db.connections.postgres import Postgres
from shortener.db.repositories.link import LinkRepository
from shortener.db.repositories.user import UserRepository
from shortener.di import di
from shortener.domain.auth.schemas import User
from shortener.domain.links.schemas import Link
from shortener.entrypoints.http_server import create_app
from shortener.services.link_cache import LinkCacheService
from shortener.services.user import AuthService
from shortener.settings import get_settings
from tests.fixtures.link import LinkFx
from tests.fixtures.user import UserFx


_SETTINGS = get_settings()


@pytest.fixture
def mock_postgres() -> AsyncMock:
    return AsyncMock(spec=Postgres)


@pytest.fixture
def mock_redis() -> AsyncMock:
    cache = AsyncMock(spec=RedisCache)
    cache.get.return_value = None
    cache.set.return_value = None
    cache.delete.return_value = None
    return cache


@pytest.fixture
def mock_link_repo() -> AsyncMock:
    return AsyncMock(spec=LinkRepository)


@pytest.fixture
def mock_user_repo() -> AsyncMock:
    return AsyncMock(spec=UserRepository)


@pytest.fixture
def e2e_auth_service(mock_user_repo) -> AuthService:
    return AuthService(config=_SETTINGS.auth, user_repo=mock_user_repo)


@pytest.fixture
def e2e_link_cache(mock_redis) -> LinkCacheService:
    return LinkCacheService(cache=mock_redis, config=_SETTINGS)


@pytest.fixture
def e2e_link_service(mock_link_repo, e2e_link_cache) -> AsyncMock:
    from shortener.services.link import LinkService

    return LinkService(repo=mock_link_repo, link_cache=e2e_link_cache)


@pytest.fixture
def app(
    mock_postgres,
    mock_redis,
    mock_link_repo,
    mock_user_repo,
    e2e_auth_service,
    e2e_link_cache,
    e2e_link_service,
):
    di.override(Postgres, instance=mock_postgres)
    di.override(RedisCache, instance=mock_redis)
    di.override(LinkRepository, instance=mock_link_repo)
    di.override(UserRepository, instance=mock_user_repo)
    di.override(AuthService, instance=e2e_auth_service)
    di.override(LinkCacheService, instance=e2e_link_cache)

    from shortener.services.link import LinkService

    di.override(LinkService, instance=e2e_link_service)

    return create_app(_SETTINGS)


@pytest.fixture
async def client(app) -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as ac:
        yield ac


@pytest.fixture
def test_user() -> User:
    return UserFx(id=1, username='testuser').to_model()


@pytest.fixture
def auth_token(e2e_auth_service) -> str:
    """Valid JWT token for 'testuser'."""
    return e2e_auth_service._issue_token('testuser')


@pytest.fixture
def auth_headers(auth_token) -> dict:
    return {'Authorization': f'Bearer {auth_token}'}


@pytest.fixture
def test_link() -> Link:
    return LinkFx(
        user_id=1,
    ).to_model()
