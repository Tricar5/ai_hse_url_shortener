import pytest

from shortener.db.repositories.link import LinkRepository
from shortener.db.repositories.user import UserRepository
from shortener.di import DI
from shortener.domain.auth.schemas import User
from shortener.domain.links.schemas import Link
from shortener.services.link import LinkService
from shortener.services.link_cache import LinkCacheService
from shortener.services.user import AuthService
from tests.fixtures.link import LinkFx
from tests.fixtures.user import UserFx


@pytest.fixture
def link_service(di_from_env: DI) -> LinkService:
    return di_from_env.resolve(LinkService)


@pytest.fixture
def auth_service(di_from_env: DI) -> AuthService:
    return di_from_env.resolve(AuthService)


@pytest.fixture
def link_cache_service(di_from_env: DI) -> LinkCacheService:
    return di_from_env.resolve(LinkCacheService)


@pytest.fixture
async def existing_user(di_from_env: DI) -> User:
    user_repo = di_from_env.resolve(UserRepository)
    user_create = UserFx().to_insert_model()
    user = await user_repo.create(obj_in=user_create)
    return user


@pytest.fixture
async def existing_link(di_from_env: DI, existing_user: User) -> Link:
    link_create = LinkFx(
        user_id=existing_user.id,
    ).to_create_model()

    link_repo = di_from_env.resolve(LinkRepository)
    return await link_repo.create(obj_in=link_create)
