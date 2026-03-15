import asyncio
from uuid import uuid4

import pytest

from shortener.di import DI
from shortener.settings import (
    AppSettings,
    get_settings,
)


pytest_plugins = ('tests.conftest_db',)


@pytest.fixture(scope='session')
def get_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop


@pytest.fixture(scope='session')
def override_settings():
    settings = get_settings()

    tmp_name = ".".join([uuid4().hex, "pytest"])
    dsn_parts = settings.db.db_dsn.split('/')
    dsn_parts[-1] = tmp_name
    settings.db.db_dsn = '/'.join(dsn_parts)
    return settings


@pytest.fixture
def di_from_env(override_settings: AppSettings) -> DI:
    return DI().register_all(override_settings)
