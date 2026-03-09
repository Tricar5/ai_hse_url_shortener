# flake8: noqa: WPS214
import datetime
from typing import Optional

from fastapi import status

from shortener.db.repositories.link import LinkRepository
from shortener.domain.internal.errors.exc import (
    ForbiddenException,
    LinkNotFoundException,
    ServiceException,
)
from shortener.domain.links.schemas import (
    Link,
    LinkUpdate,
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

    async def create_link(self, create_link: LinkCreateRequest) -> Link:
        if not create_link.alias:
            create_link.alias = await self._generate_unique_code()
        elif await self.get_actual_link_by_alias(create_link.alias) is not None:
            raise ServiceException(
                status_code=status.HTTP_400_BAD_REQUEST,
                message=f"Alias '{create_link.alias}' is already taken",
            )

        link = await self._repo.create(obj_in=create_link.to_entity())
        await self._cache.set_link(link)
        return link

    async def get_actual_link_by_alias(self, alias: str) -> Optional[Link]:
        actual_links = await self._repo.get_by_filters(
            alias=alias,
            expires_at__gte=datetime.datetime.now(),
        )
        if not actual_links:
            return None
        return actual_links[0]

    async def get_url(self, alias: str) -> Link:
        link = await self.get_actual_link_by_alias(alias)
        if not link:
            raise LinkNotFoundException(alias)

        if not is_expired(link):
            await self._cache.invalidate(alias)
            raise LinkNotFoundException(alias)

        await self._cache.set_link(link)
        return link

    async def increment_click(self, alias: str) -> None:
        await self._repo.increment_click(alias)

    async def search_link(self, alias: str) -> list[Link]:
        links = await self._repo.get_by_filters(alias=alias)
        if not links:
            raise LinkNotFoundException(alias)
        return links

    async def delete_link(self, alias: str, caller_id: int | None = None) -> None:
        link = await self._repo.get_by_alias(alias)
        if link is None:
            raise LinkNotFoundException(alias)
        self._check_ownership(link, caller_id)
        await self._repo.remove_by_alias(alias)
        await self._cache.invalidate(alias)

    async def update_link(
        self,
        alias: str,
        update_link: LinkUpdate,
        caller_id: int | None = None,
    ) -> Link:
        link = await self._repo.get_by_alias(alias)
        if link is None:
            raise LinkNotFoundException(alias)
        self._check_ownership(link, caller_id)

        old_alias = link.alias
        link = await self._repo.update(
            obj_id=link.id,
            obj_in=update_link.model_dump(exclude_none=True),
        )
        if link.alias != old_alias:
            await self._cache.invalidate(old_alias)
        await self._cache.set_link(link)
        return link

    async def get_links(self, filters: LinkFilter) -> list[Link]:
        return await self._repo.get_by_filters(
            **filters.model_dump(exclude_none=True),
        )

    def _check_ownership(self, link: Link, caller_id: int | None) -> None:
        if link.user_id is not None and link.user_id != caller_id:
            raise ForbiddenException()

    async def _generate_unique_code(self) -> str:
        code = generate_alias()
        if not await self._repo.get_by_alias(code):
            return code
        raise ServiceException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message='Failed to generate a unique short code, please retry',
        )
