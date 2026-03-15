"""Integration tests for AuthService (with mocked user repo)."""

from unittest.mock import AsyncMock

import pytest

from shortener.domain.auth.schemas import (
    User,
    UserCreate,
)
from shortener.domain.internal.errors.exc import ServiceException
from shortener.services.user import AuthService
from tests.fixtures.user import UserFx


@pytest.fixture
def user() -> User:
    return UserFx().to_model()


async def test_register_new_user(
    auth_service: AuthService,
) -> None:
    user_create = UserFx().to_create_model()

    result = await auth_service.register(
        user_create,
    )
    assert result.username == user_create.username


async def test_register_duplicate_username(
    auth_service: AuthService,
    existing_user: User,
) -> None:
    with pytest.raises(ServiceException) as exc_info:
        await auth_service.register(
            UserCreate(username=existing_user.username, password='secret123')
        )
    assert exc_info.value.status_code == 409


@pytest.mark.skip
async def test_login_success(
    auth_service: AuthService,
    existing_user: User,
) -> None:
    result = await auth_service.login(
        existing_user.username, existing_user.hashed_password
    )
    assert result.access_token is not None
    assert result.token_type == 'bearer'


@pytest.mark.skip
async def test_login_wrong_password(
    auth_service: AuthService,
    mock_user_repo: AsyncMock,
    user: User,
):
    mock_user_repo.get_by_username.return_value = user

    with pytest.raises(ServiceException) as exc_info:
        await auth_service.login(user.username, 'wrongpassword')
    assert exc_info.value.status_code == 401


async def test_login_unknown_user(
    auth_service: AuthService,
):
    with pytest.raises(ServiceException) as exc_info:
        await auth_service.login('nobody', 'password')
    assert exc_info.value.status_code == 401


def test_valid_token(auth_service: AuthService):
    token = auth_service._issue_token('testuser')
    payload = auth_service.validate_token(f'Bearer {token}')
    assert payload.user == 'testuser'


# def test_invalid_token_raises(auth_service: AuthService):
#     with pytest.raises(Exception):
#         auth_service.validate_token('Bearer invalid.jwt.token')
#
#
# def test_empty_token_raises(auth_service: AuthService):
#     with pytest.raises(Exception):
#         auth_service.validate_token(None)
#
#
# def test_admin_user(auth_service: AuthService):
#     payload = TokenPayload.model_validate({'u': 'hse-vector', 'i': 'url-shortener'})
#     assert auth_service.is_admin(payload) is True
#
#
# def test_regular_user(auth_service: AuthService):
#     payload = TokenPayload.model_validate({'u': 'regular', 'i': 'url-shortener'})
#     assert auth_service.is_admin(payload) is False
#
#
# def test_hash_and_verify(auth_service: AuthService):
#     hashed = auth_service._hash_password('mypassword')
#     assert auth_service._verify_password('mypassword', hashed) is True
#
#
# def test_wrong_password(auth_service: AuthService):
#     hashed = auth_service._hash_password('mypassword')
#     assert auth_service._verify_password('wrong', hashed) is False
#
#
# def test_malformed_hash(auth_service: AuthService):
#     assert auth_service._verify_password('pw', 'nodoallarsign') is False
#
#
# def test_different_salts(auth_service: AuthService):
#     h1 = auth_service._hash_password('same')
#     h2 = auth_service._hash_password('same')
#     assert h1 != h2
