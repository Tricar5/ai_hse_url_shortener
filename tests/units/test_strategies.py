import datetime

import pytest

from shortener.domain.links.strategies import (
    AnonymousLinkCreateStrategy,
    AuthenticatedLinkCreateStrategy,
)
from shortener.domain.schemas.links import LinkCreateRequest


_NOW = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)


@pytest.fixture
def anonymous_strategy() -> AnonymousLinkCreateStrategy:
    return AnonymousLinkCreateStrategy()


@pytest.fixture
def authenticated_strategy() -> AuthenticatedLinkCreateStrategy:
    return AuthenticatedLinkCreateStrategy()


@pytest.fixture
def create_request() -> LinkCreateRequest:
    return LinkCreateRequest(
        alias='custom',
        url='https://example.com',
        expires_at=_NOW + datetime.timedelta(days=3),
    )


def test_nullifies_alias(
    anonymous_strategy: AnonymousLinkCreateStrategy,
    create_request: LinkCreateRequest,
):
    result = anonymous_strategy.build(create_request)
    assert result.alias is None


def test_nullifies_expires_at(
    anonymous_strategy: AnonymousLinkCreateStrategy,
    create_request: LinkCreateRequest,
):
    result = anonymous_strategy.build(create_request)
    assert result.expires_at is None


def test_preserves_url(
    anonymous_strategy: AnonymousLinkCreateStrategy,
    create_request: LinkCreateRequest,
):
    result = anonymous_strategy.build(create_request)
    assert result.url == 'https://example.com'


def test_preserves_alias(
    authenticated_strategy: AuthenticatedLinkCreateStrategy,
    create_request: LinkCreateRequest,
):
    result = authenticated_strategy.build(create_request)
    assert result.alias == 'custom'


def test_preserves_expires_at(
    authenticated_strategy: AuthenticatedLinkCreateStrategy,
    create_request: LinkCreateRequest,
):
    result = authenticated_strategy.build(create_request)
    assert result.expires_at is not None


def test_preserves_url_auth(
    authenticated_strategy: AuthenticatedLinkCreateStrategy,
    create_request: LinkCreateRequest,
):
    result = authenticated_strategy.build(create_request)
    assert result.url == 'https://example.com'
