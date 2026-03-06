import datetime
import secrets
import string

from shortener.adapters.cache import RedisCache
from shortener.db.repositories.link import LinkRepository
from shortener.domain.links.schemas import (
    Link,
    LinkCreate,
)
from shortener.domain.internal.errors.exc import ModelException


_ALPHABET = string.ascii_letters + string.digits
_CODE_LENGTH = 8
_CACHE_PREFIX = 'short:'


def _generate_short_code(length: int = _CODE_LENGTH) -> str:
    return ''.join(secrets.choice(_ALPHABET) for _ in range(length))


class LinkService:
    def __init__(self, repo: LinkRepository, cache: RedisCache) -> None:
        self._repo = repo
        self._cache = cache

    async def create_link(
        self,
        original_url: str,
        custom_alias: str | None = None,
        expires_at: datetime.datetime | None = None,
    ) -> Link:
        if custom_alias is not None:
            if await self._repo.short_code_exists(custom_alias):
                raise ModelException(f"Alias '{custom_alias}' is already taken")
            short_code = custom_alias
        else:
            short_code = await self._generate_unique_code()

        link = await self._repo.create(
            LinkCreate(
                short_code=short_code,
                original_url=original_url,
                expires_at=expires_at,
            )
        )
        await self._cache.set(_CACHE_PREFIX + short_code, original_url)
        return link

    async def resolve_link(self, short_code: str) -> str:
        cached = await self._cache.get(_CACHE_PREFIX + short_code)
        if cached is not None:
            await self._repo.increment_click(short_code)
            return cached

        link = await self._repo.get_by_short_code(short_code)
        if link is None:
            raise ModelException(f"Short link '{short_code}' not found")

        self._check_expiry(link)

        await self._repo.increment_click(short_code)
        await self._cache.set(_CACHE_PREFIX + short_code, link.original_url)
        return link.original_url

    async def get_stats(self, short_code: str) -> Link:
        link = await self._repo.get_by_short_code(short_code)
        if link is None:
            raise ModelException(f"Short link '{short_code}' not found")
        self._check_expiry(link)
        return link

    async def delete_link(self, short_code: str) -> None:
        deleted = await self._repo.delete(short_code)
        if not deleted:
            raise ModelException(f"Short link '{short_code}' not found")
        await self._cache.delete(_CACHE_PREFIX + short_code)

    async def update_link(
        self,
        short_code: str,
        new_original_url: str | None = None,
        new_short_code: str | None = None,
    ) -> Link:
        link = await self._repo.get_by_short_code(short_code)
        if link is None:
            raise ModelException(f"Short link '{short_code}' not found")
        self._check_expiry(link)

        if new_short_code is not None and new_short_code != short_code:
            if await self._repo.short_code_exists(new_short_code):
                raise ModelException(f"Short code '{new_short_code}' is already taken")
            updated = await self._repo.update_short_code(short_code, new_short_code)
            await self._cache.delete(_CACHE_PREFIX + short_code)
            if updated:
                await self._cache.set(_CACHE_PREFIX + new_short_code, updated.original_url)
            return updated or link

        if new_original_url is not None:
            updated = await self._repo.update_original_url(short_code, new_original_url)
            await self._cache.delete(_CACHE_PREFIX + short_code)
            if updated:
                await self._cache.set(_CACHE_PREFIX + short_code, updated.original_url)
            return updated or link

        return link

    async def search_by_original_url(self, original_url: str) -> Link:
        link = await self._repo.get_by_original_url(original_url)
        if link is None:
            raise ModelException(f"No short link found for URL '{original_url}'")
        return link

    async def _generate_unique_code(self) -> str:
        for _ in range(10):
            code = _generate_short_code()
            if not await self._repo.short_code_exists(code):
                return code
        raise ModelException('Failed to generate a unique short code, please retry')

    def _check_expiry(self, link: Link) -> None:
        if link.expires_at is not None:
            now = datetime.datetime.now(tz=datetime.timezone.utc)
            if link.expires_at <= now:
                raise ModelException(f"Short link '{link.short_code}' has expired")
