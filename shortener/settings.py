from functools import lru_cache

from dotenv import (
    find_dotenv,
    load_dotenv,
)
from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class _Settings(BaseSettings):
    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra='ignore',
    )


class AuthConfig(_Settings):
    auth_public_key: str
    auth_private_key: str


class DbConfig(_Settings):
    db_dsn: str
    min_db_pool_size: int = 2
    max_db_pool_size: int = 5

    @property
    def async_db_dsn(self) -> str:
        return self.db_dsn.replace('postgresql://', 'postgresql+asyncpg://')


class RedisConfig(_Settings):
    redis_dsn: str = 'redis://localhost:6379/0'
    redis_ttl: int = 3600


class BizConfig(_Settings):
    default_expires_days: int = 7


class AppSettings(_Settings):
    app_name: str = 'url_shortener'
    auth: AuthConfig = Field(default_factory=AuthConfig)
    db: DbConfig = Field(default_factory=DbConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    biz: BizConfig = Field(default_factory=BizConfig)


@lru_cache(maxsize=1)
def get_settings(env_file: str = '.env') -> AppSettings:
    """Settings Factory"""
    load_dotenv(find_dotenv(env_file))
    return AppSettings()


settings = get_settings()
