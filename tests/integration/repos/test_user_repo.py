"""Integration tests for UserRepository — real DB."""

import pytest

from shortener.db.repositories.user import UserRepository
from shortener.domain.auth.schemas import (
    User,
    UserInsert,
)
from tests.fixtures.user import UserFx


@pytest.fixture
def user_insert_fx() -> UserFx:
    return UserFx()


async def test_create_user(
    user_repo: UserRepository,
    user_insert_fx: UserFx,
):
    insert = UserInsert(
        username=user_insert_fx.username,
        hashed_password=user_insert_fx.hashed_password,
    )
    result = await user_repo.create(obj_in=insert)

    assert isinstance(result, User)
    assert result.username == user_insert_fx.username
    assert result.id is not None


async def test_get_user_by_id(
    user_repo: UserRepository,
    user_insert_fx: UserFx,
):
    insert = UserInsert(
        username=user_insert_fx.username,
        hashed_password=user_insert_fx.hashed_password,
    )
    created = await user_repo.create(obj_in=insert)

    fetched = await user_repo.get(created.id)
    assert fetched is not None
    assert fetched.id == created.id
    assert fetched.username == created.username


async def test_get_user_by_id_not_found(user_repo: UserRepository):
    result = await user_repo.get(99999)
    assert result is None


async def test_get_by_username(
    user_repo: UserRepository,
    user_insert_fx: UserFx,
):
    insert = UserInsert(
        username=user_insert_fx.username,
        hashed_password=user_insert_fx.hashed_password,
    )
    created = await user_repo.create(obj_in=insert)

    fetched = await user_repo.get_by_username(user_insert_fx.username)
    assert fetched is not None
    assert fetched.id == created.id


async def test_get_by_username_not_found(user_repo: UserRepository):
    result = await user_repo.get_by_username('nonexistent_user_xyz')
    assert result is None


async def test_update_user(
    user_repo: UserRepository,
    user_insert_fx: UserFx,
):
    insert = UserInsert(
        username=user_insert_fx.username,
        hashed_password=user_insert_fx.hashed_password,
    )
    created = await user_repo.create(obj_in=insert)

    updated = await user_repo.update(
        obj_id=created.id,
        obj_in={'hashed_password': 'newsalt$newhash'},
    )
    assert updated.hashed_password == 'newsalt$newhash'
    assert updated.id == created.id


async def test_remove_user(
    user_repo: UserRepository,
    user_insert_fx: UserFx,
):
    insert = UserInsert(
        username=user_insert_fx.username,
        hashed_password=user_insert_fx.hashed_password,
    )
    created = await user_repo.create(obj_in=insert)

    removed = await user_repo.remove(obj_id=created.id)
    assert removed is not None
    assert removed.id == created.id

    fetched = await user_repo.get(created.id)
    assert fetched is None


async def test_remove_user_not_found(user_repo: UserRepository):
    result = await user_repo.remove(obj_id=99999)
    assert result is None
