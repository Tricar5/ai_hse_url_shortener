import datetime

from dishka.integrations.fastapi import FromDishka
from fastapi import (
    APIRouter,
    status,
)
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from shortener.domain.links.schemas import Link
from shortener.services.link_service import LinkService


router = APIRouter()


class ShortenRequest(BaseModel):
    original_url: str
    custom_alias: str | None = None
    expires_at: datetime.datetime | None = None


class ShortenResponse(BaseModel):
    short_code: str
    original_url: str
    expires_at: datetime.datetime | None


class UpdateLinkRequest(BaseModel):
    original_url: str | None = None
    new_short_code: str | None = None


@router.post('/shorten', response_model=ShortenResponse, status_code=status.HTTP_201_CREATED)
async def shorten_link(
    body: ShortenRequest,
    service: FromDishka[LinkService],
) -> ShortenResponse:
    link = await service.create_link(
        original_url=body.original_url,
        custom_alias=body.custom_alias,
        expires_at=body.expires_at,
    )
    return ShortenResponse(
        short_code=link.short_code,
        original_url=link.original_url,
        expires_at=link.expires_at,
    )


@router.get('/search', response_model=Link)
async def search_by_original_url(
    original_url: str,
    service: FromDishka[LinkService],
) -> Link:
    return await service.search_by_original_url(original_url)


@router.get('/{short_code}/stats', response_model=Link)
async def get_link_stats(
    short_code: str,
    service: FromDishka[LinkService],
) -> Link:
    return await service.get_stats(short_code)


@router.get('/{short_code}')
async def redirect_link(
    short_code: str,
    service: FromDishka[LinkService],
) -> RedirectResponse:
    original_url = await service.resolve_link(short_code)
    return RedirectResponse(url=original_url, status_code=status.HTTP_302_FOUND)


@router.delete('/{short_code}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    short_code: str,
    service: FromDishka[LinkService],
) -> None:
    await service.delete_link(short_code)


@router.put('/{short_code}', response_model=Link)
async def update_link(
    short_code: str,
    body: UpdateLinkRequest,
    service: FromDishka[LinkService],
) -> Link:
    return await service.update_link(
        short_code=short_code,
        new_original_url=body.original_url,
        new_short_code=body.new_short_code,
    )
