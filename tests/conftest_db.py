from types import SimpleNamespace

import pytest
from alembic.command import upgrade
from alembic.config import Config
from pytest_async_sqlalchemy import (
    create_database,
    drop_database,
)
from sqlalchemy.ext.asyncio import AsyncSession

from shortener.db.connections.postgres import Postgres
from shortener.settings import (
    AppSettings,
    get_settings,
)
from tests.utils import make_alembic_config


@pytest.fixture
async def database(
    get_postgres,
    migrated_postgres,
    override_settings,
) -> AsyncSession:
    settings = override_settings
    pg = Postgres(settings.db)
    return pg


@pytest.fixture
async def alembic_config(get_postgres) -> Config:
    cmd_options = SimpleNamespace(
        config='shortener/db/',
        name='alembic',
        pg_url=get_postgres,
        raiseerr=False,
        x=None,
    )
    return make_alembic_config(cmd_options)


@pytest.fixture(autouse=True)
async def migrated_postgres(alembic_config: Config):
    upgrade(alembic_config, 'head')


@pytest.fixture(autouse=True)
async def get_postgres(override_settings: AppSettings) -> str:
    settings = get_settings()
    await create_database(settings.db.async_db_dsn)
    try:
        yield settings.db.db_dsn
    finally:
        await drop_database(settings.db.async_db_dsn)
