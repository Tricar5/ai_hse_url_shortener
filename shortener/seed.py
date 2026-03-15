"""
Seed the database with 100_000 random link records.

Usage:
    python -m shortener.seed
"""

import asyncio
import logging
import secrets
import string
import time
from typing import Any

from faker import Faker
from sqlalchemy import text

from shortener.db.connections.postgres import Postgres
from shortener.domain.links.utils import generate_biz_expires_at
from shortener.settings import get_settings


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.WARNING, format='%(asctime)s %(levelname)s %(message)s')

TOTAL_RECORDS = 100_000
BATCH_SIZE = 5_000

_ALPHABET = string.ascii_letters + string.digits
_ALIAS_LEN = 8

faker = Faker()


def _generate_alias() -> str:
    return ''.join(secrets.choice(_ALPHABET) for _ in range(_ALIAS_LEN))


def _build_batch(size: int) -> list[dict[str, Any]]:
    rows = []
    for _ in range(size):
        rows.append(
            {
                'alias': _generate_alias(),
                'url': faker.url(schemes=['https']),
                'user_id': None,
                'click_count': 0,
                'expires_at': generate_biz_expires_at(),
            }
        )
    return rows


async def seed() -> None:
    settings = get_settings()
    pg = Postgres(config=settings.db)

    logger.info('Seeding %d records (batch size=%d)...', TOTAL_RECORDS, BATCH_SIZE)
    start = time.perf_counter()

    insert_sql = text(
        'INSERT INTO links (alias, url, user_id, click_count, expires_at) '
        'VALUES (:alias, :url, :user_id, :click_count, :expires_at)'
    )

    inserted = 0
    for batch_num in range(0, TOTAL_RECORDS, BATCH_SIZE):
        size = min(BATCH_SIZE, TOTAL_RECORDS - batch_num)
        batch = _build_batch(size)

        async with pg.session() as session:
            await session.execute(insert_sql, batch)  # noqa: WPS476

        inserted += size
        logger.info('  inserted %d / %d', inserted, TOTAL_RECORDS)

    elapsed = time.perf_counter() - start
    logger.info(
        'Done. %d records in %.1fs (%.0f rec/s)',
        TOTAL_RECORDS,
        elapsed,
        TOTAL_RECORDS / elapsed,
    )

    await pg.engine.dispose()


if __name__ == '__main__':
    asyncio.run(seed())
