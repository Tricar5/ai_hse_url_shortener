# flake8: noqa: WPS100
import datetime
import secrets
import string

from shortener.domain.links.schemas import Link
from shortener.settings import settings


_ALPHABET = string.ascii_letters + string.digits
_CODE_LENGTH = 8
_CACHE_PREFIX = 'short'


def generate_key(alias: str) -> str:
    return f'{_CACHE_PREFIX}{alias}'


def generate_alias(length: int = _CODE_LENGTH) -> str:
    return ''.join(secrets.choice(_ALPHABET) for _ in range(length))


def generate_biz_expires_at() -> datetime.datetime:
    return datetime.datetime.now(tz=datetime.timezone.utc) + datetime.timedelta(
        days=settings.biz.default_expires_days
    )


def is_expired(link: Link) -> bool:
    """Returns True if the link is still valid (not expired)."""
    return link.expires_at < datetime.datetime.now(tz=datetime.timezone.utc)
