import datetime

import pytest

from shortener.domain.links.schemas import Link
from shortener.domain.links.utils import (
    generate_alias,
    generate_biz_expires_at,
    generate_key,
    is_expired,
)
from tests.fixtures.link import LinkFx


_NOW = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)


@pytest.fixture
def active_link() -> Link:
    fx = LinkFx(
        expires_at=generate_biz_expires_at(),
    )
    return fx.to_model()


@pytest.fixture
def expired_link() -> Link:
    fx = LinkFx(
        expires_at=_NOW - datetime.timedelta(days=1),
        created_at=_NOW - datetime.timedelta(days=30),
        updated_at=_NOW - datetime.timedelta(days=30),
    )
    return fx.to_model()


def test_prefix():
    assert generate_key('abc') == 'shortabc'


def test_empty_alias():
    assert generate_key('') == 'short'


def test_default_length():
    alias = generate_alias()
    assert len(alias) == 8


def test_custom_length():
    alias = generate_alias(length=12)
    assert len(alias) == 12


def test_alphanumeric():
    alias = generate_alias()
    assert alias.isalnum()


def test_uniqueness():
    aliases = {generate_alias() for _ in range(100)}
    assert len(aliases) == 100


def test_returns_future_datetime():
    result = generate_biz_expires_at()
    assert result > datetime.datetime.now(tz=datetime.timezone.utc)


def test_config_days():
    result = generate_biz_expires_at()
    now = datetime.datetime.now(tz=datetime.timezone.utc)
    delta = result - now
    assert 6 <= delta.days <= 7


def test_active_link_not_expired(active_link: Link):
    assert is_expired(active_link) is False


def test_expired_link_is_expired(expired_link: Link):
    assert is_expired(expired_link) is True
