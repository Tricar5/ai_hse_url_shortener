from dishka import (
    Provider,
    Scope,
    make_container,
    provide,
)

from shortener.adapters.cache import RedisCache
from shortener.db.connections.base import Connector
from shortener.db.connections.postgres import Postgres
from shortener.db.repositories.link import LinkRepository
from shortener.domain.internal.metrics.instrumentator import MetricsInstrumentator
from shortener.services.link_cache_service import LinkCacheService
from shortener.services.link_service import LinkService
from shortener.settings import (
    AppSettings,
    get_settings,
)


class AppProvider(Provider):

    @provide(scope=Scope.APP)
    def get_settings(self) -> AppSettings:
        return get_settings()

    @provide(scope=Scope.APP)
    def get_metrics(self) -> MetricsInstrumentator:
        return MetricsInstrumentator()

    @provide(scope=Scope.APP)
    def get_connection(self, settings: AppSettings) -> Connector:
        return Postgres(settings.db)

    @provide(scope=Scope.APP)
    def get_cache(self, settings: AppSettings) -> RedisCache:
        return RedisCache(settings.redis)

    @provide(scope=Scope.APP)
    def get_link_cache_service(self, cache: RedisCache) -> LinkCacheService:
        return LinkCacheService(cache)

    @provide(scope=Scope.APP)
    def get_link_repo(self, conn: Connector) -> LinkRepository:
        return LinkRepository(conn)

    @provide(scope=Scope.APP)
    def get_link_service(
        self, repo: LinkRepository, link_cache: LinkCacheService
    ) -> LinkService:
        return LinkService(repo, link_cache)


di = make_container(AppProvider())
