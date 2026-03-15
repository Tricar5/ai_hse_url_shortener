"""Fixtures for repository integration tests — real DB with migrations."""

import pytest

from shortener.db.connections.postgres import Postgres
from shortener.db.repositories.link import LinkRepository
from shortener.db.repositories.user import UserRepository


@pytest.fixture
def user_repo(database: Postgres) -> UserRepository:
    return UserRepository(conn=database)


@pytest.fixture
def link_repo(database: Postgres) -> LinkRepository:
    return LinkRepository(conn=database)
