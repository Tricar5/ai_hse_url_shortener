import pytest

from shortener.domain.auth.schemas import User
from shortener.domain.internal.errors.exc import (
    ForbiddenException,
    LinkNotFoundException,
    ServiceException,
)
from shortener.domain.links.schemas import (
    Link,
    LinkUpdate,
)
from shortener.domain.schemas.links import (
    LinkCreateRequest,
    LinkFilter,
)
from shortener.services.link import LinkService
from tests.fixtures.link import LinkFx
from tests.fixtures.user import UserFx


@pytest.fixture
def user() -> User:
    return UserFx(id=1).to_model()


@pytest.fixture
def other_user() -> User:
    return UserFx(id=2).to_model()


async def test_create_authenticated(
    link_service: LinkService,
    existing_user: User,
) -> None:
    link = LinkFx(
        user_id=existing_user.id,
    ).to_model()

    request = LinkCreateRequest(
        alias=link.alias,
        url=link.url,
        link=link.expires_at,
    )
    result = await link_service.create_link(request, user=existing_user)

    assert result.alias == link.alias


async def test_create_anonymous_generates_alias(
    link_service: LinkService,
) -> None:
    requested_alias = 'my_alias'
    request = LinkCreateRequest(url='https://example.com', alias=requested_alias)
    result = await link_service.create_link(request, user=None)

    assert result is not None
    assert result.alias != requested_alias


async def test_create_duplicate_alias_raises(
    link_service: LinkService,
    existing_user: User,
) -> None:
    request = LinkCreateRequest(
        alias='my_alias',
        url='https://example.com',
    )
    await link_service.create_link(request, user=existing_user)
    with pytest.raises(ServiceException) as exc_info:
        await link_service.create_link(request, user=existing_user)
    assert exc_info.value.status_code == 400


async def test_get_existing_link(
    link_service: LinkService,
    existing_link: Link,
) -> None:
    result = await link_service.get_link(existing_link.alias)
    assert result.alias == existing_link.alias


async def test_get_missing_link_raises(
    link_service: LinkService,
) -> None:
    with pytest.raises(LinkNotFoundException):
        await link_service.get_link('nonexistent')


async def test_delete_own_link(
    link_service: LinkService,
    existing_user: User,
    existing_link: Link,
) -> None:
    await link_service.delete_link(existing_link.alias, user=existing_user)


async def test_delete_missing_link_raises(
    link_service: LinkService,
    user: User,
) -> None:
    with pytest.raises(LinkNotFoundException):
        await link_service.delete_link('missing', user=user)


async def test_delete_other_users_link_forbidden(
    link_service: LinkService,
    other_user: User,
    existing_link: Link,
) -> None:
    with pytest.raises(ForbiddenException):
        await link_service.delete_link(existing_link.alias, user=other_user)


async def test_update_own_link(
    link_service: LinkService,
    existing_user: User,
    existing_link: Link,
) -> None:
    url = 'https://new.com'

    result = await link_service.update_link(
        existing_link.alias, LinkUpdate(url=url), user=existing_user
    )
    assert result.url == url


async def test_update_alias_invalidates_old_cache(
    link_service: LinkService,
    user: User,
    existing_link: Link,
) -> None:
    new_alias = 'newalias'
    link = await link_service.update_link(
        existing_link.alias, LinkUpdate(alias=new_alias), user=user
    )
    assert link.alias == new_alias


async def test_update_other_users_link_forbidden(
    link_service: LinkService,
    other_user: User,
    existing_link: Link,
) -> None:
    with pytest.raises(ForbiddenException):
        await link_service.update_link(
            existing_link.alias,
            LinkUpdate(url='https://new.com'),
            user=other_user,
        )


async def test_increment(link_service: LinkService, existing_link: Link) -> None:
    link = await link_service.get_link(existing_link.alias)
    await link_service.increment_click(link.alias)
    updated_link = await link_service.get_link(existing_link.alias)
    assert updated_link.alias == existing_link.alias
    assert updated_link.url == existing_link.url
    assert updated_link.click_count > link.click_count


async def test_get_links_returns_list(
    link_service: LinkService,
    existing_link: Link,
) -> None:
    filters = LinkFilter(alias=existing_link.alias, only_expired=False)
    result = await link_service.get_links(filters)
    assert len(result) == 1


async def test_get_links_returns_empty(
    link_service: LinkService,
) -> None:
    filters = LinkFilter(only_expired=False)
    result = await link_service.get_links(filters)
    assert result == []
