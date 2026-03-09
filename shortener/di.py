from pathlib import Path
from typing import (
    Any,
    Callable,
    Final,
    Type,
    TypeVar,
)

from punq import (
    Container,
    Scope,
)

from shortener.adapters.cache import RedisCache
from shortener.db.connections.postgres import Postgres
from shortener.db.repositories.link import LinkRepository
from shortener.domain.internal.metrics.instrumentator import MetricsInstrumentator
from shortener.services.link_cache_service import LinkCacheService
from shortener.services.link_service import LinkService
from shortener.settings import (
    AppSettings,
    get_settings,
)


ClassT = TypeVar('ClassT')


class DI:
    def __init__(self) -> None:
        self._container = Container()

    def register_all(self, settings: AppSettings) -> 'DI':
        self._container.register(
            AppSettings,
            instance=settings,
            scope=Scope.singleton,
        )
        self._register_infrastructure(settings)
        self._register_repos()
        self._register_services()
        return self

    def override(
        self,
        class_type: Type[ClassT],
        **kwargs: Any,
    ) -> None:
        self._container.register(class_type, **kwargs)
        self._container.resolve_all(class_type)

    def resolve(self, class_type: Type[ClassT]) -> ClassT:
        return self._container.resolve(class_type)

    def provide(self, class_type: Type[ClassT]) -> Callable[[], ClassT]:
        return lambda: self._container.resolve(class_type)

    def _register_infrastructure(self, settings: AppSettings) -> None:
        self._container.register(
            MetricsInstrumentator,
            instance=MetricsInstrumentator(),
            scope=Scope.singleton,
        )
        self._container.register(
            Postgres,
            factory=lambda: Postgres(settings.db),
            scope=Scope.singleton,
        )
        self._container.register(
            RedisCache,
            factory=lambda: RedisCache(settings.redis),
            scope=Scope.singleton,
        )

    def _register_repos(self) -> None:
        self._container.register(
            LinkRepository,
            scope=Scope.singleton,
        )

    def _register_services(self) -> None:
        self._container.register(
            LinkCacheService,
            scope=Scope.singleton,
        )
        self._container.register(
            LinkService,
            scope=Scope.singleton,
        )


ROOT_PATH = Path(__file__).parent.parent
SETTINGS_PATH = ROOT_PATH / 'settings'
di: Final[DI] = DI().register_all(settings=get_settings())
