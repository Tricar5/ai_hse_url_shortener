import logging

from redis import asyncio as aioredis

from shortener.settings import RedisConfig


logger = logging.getLogger(__name__)


class RedisCache:
    def __init__(self, config: RedisConfig) -> None:
        self._client: aioredis.Redis = aioredis.from_url(
            config.redis_dsn,
            decode_responses=True,
        )
        self._ttl = config.redis_ttl

    async def get(self, key: str) -> str | None:
        try:
            return await self._client.get(key)
        except Exception:
            logger.exception('Redis GET failed for key=%s', key)
            return None

    async def set(
        self,
        key: str,
        value: str,  # noqa: WPS110
        ttl: int | None = None,
    ) -> None:
        try:
            await self._client.set(key, value, ex=ttl or self._ttl)
        except Exception:
            logger.exception('Redis SET failed for key=%s', key)

    async def delete(self, key: str) -> None:
        try:
            await self._client.delete(key)
        except Exception:
            logger.exception('Redis DELETE failed for key=%s', key)

    async def close(self) -> None:
        await self._client.aclose()
