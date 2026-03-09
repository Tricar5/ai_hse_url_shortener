# flake8: noqa: WPS214
import datetime
from _ast import alias
from typing import Optional

from fastapi import status

from shortener.db.repositories.link import LinkRepository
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
from shortener.domain.links.strategies import (
    AnonymousLinkCreateStrategy,
    AuthenticatedLinkCreateStrategy,
)
from shortener.domain.links.utils import (
    generate_alias,
    is_expired,
)
from shortener.domain.schemas.links import (
    LinkCreateRequest,
    LinkFilter,
)
from shortener.services.link_cache import LinkCacheService


class LinkService:
    def __init__(
        self,
        repo: LinkRepository,
        link_cache: LinkCacheService,
    ) -> None:
        self._repo = repo
        self._cache = link_cache

    async def create_link(
        self,
        request: LinkCreateRequest,
        user: Optional[User] = None,
    ) -> Link:
        strategy = (
            AuthenticatedLinkCreateStrategy()
            if user is not None
            else AnonymousLinkCreateStrategy()
        )
        request = strategy.build(request)

        if not request.alias:
            request.alias = await self._generate_unique_code()
        links = await self.get_links(
            LinkFilter(
                alias=request.alias,
                expires_at__gte=datetime.datetime.now(),
                only_expired=False,
            )
        )
        if links:
            raise ServiceException(
                status_code=status.HTTP_400_BAD_REQUEST,
                message=f"Alias '{request.alias}' is already taken",
            )

        link = await self._repo.create(obj_in=request.to_entity(user))
        await self._cache.set_link(link)
        return link

    async def get_links(self, filters: LinkFilter) -> list[Link]:
        return await self._repo.get_by_filters(
            **filters.model_dump(exclude_none=True),
        )

    async def get_link(self, alias: str) -> Link:
        actual_links = await self._repo.get_by_filters(
            alias=alias,
            expires_at__gte=datetime.datetime.now(),
            only_expired=False,
        )

        if not actual_links:
            raise LinkNotFoundException(alias)
        link = actual_links[0]

        if not is_expired(link):
            await self._cache.invalidate(alias)

        await self._cache.set_link(link)

        return link

    async def increment_click(self, alias: str) -> None:
        await self._repo.increment_click(alias)

    async def delete_link(
        self,
        alias: str,
        user: User,
    ) -> None:
        link = await self._repo.get_by_alias(alias)
        if link is None:
            raise LinkNotFoundException(alias)
        self._check_ownership(link, user)
        await self._repo.remove_by_alias(alias)
        await self._cache.invalidate(alias)

    async def update_link(
        self,
        alias: str,
        update_link: LinkUpdate,
        user: User,
    ) -> Link:
        link = await self._repo.get_by_alias(alias)
        if link is None:
            raise LinkNotFoundException(alias)
        self._check_ownership(link, user)

        old_alias = link.alias
        link = await self._repo.update(
            obj_id=link.id,
            obj_in=update_link.model_dump(exclude_none=True),
        )
        if link.alias != old_alias:
            await self._cache.invalidate(old_alias)
        await self._cache.set_link(link)
        return link

    def _check_ownership(
        self,
        link: Link,
        user: User,
    ) -> None:
        if link.user_id is not None and link.user_id != user.id:
            raise ForbiddenException()

    async def _generate_unique_code(self) -> str:
        code = generate_alias()
        if not await self._repo.get_by_alias(code):
            return code
        raise ServiceException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message='Failed to generate a unique short code, please retry',
        )
