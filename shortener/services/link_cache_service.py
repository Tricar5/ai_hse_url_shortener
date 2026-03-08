import datetime

from shortener.adapters.cache import RedisCache
from shortener.domain.links.schemas import Link
from shortener.domain.links.utils import generate_key


class LinkCacheService:
    def __init__(self, cache: RedisCache) -> None:
        self._cache = cache

    async def get_url(self, alias: str) -> str | None:
        return await self._cache.get(generate_key(alias))

    async def set_link(self, link: Link) -> None:
        await self._cache.set(
            key=generate_key(link.alias),
            value=link.url,
            ttl=self._ttl(link),
        )

    async def invalidate(self, alias: str) -> None:
        await self._cache.delete(generate_key(alias))

    def _ttl(self, link: Link) -> int | None:
        if link.expires_at is None:
            return None
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        seconds = int((link.expires_at - now).total_seconds())
        return max(seconds, 1)
