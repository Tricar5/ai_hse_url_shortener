from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Query,
)
from starlette import status

from shortener.di import di
from shortener.domain.schemas.links import (
    LinkFilter,
    ShortenLinksResponse,
)
from shortener.services.link import LinkService


stat_router = APIRouter(
    prefix='/links',
    tags=['Links Statistics'],
)


@stat_router.get(
    '/search',
    response_model=ShortenLinksResponse,
    status_code=status.HTTP_200_OK,
    tags=['Links'],
)
async def get_links(
    filters: Annotated[LinkFilter, Query()],
    service: LinkService = Depends(di.provide(LinkService)),
) -> ShortenLinksResponse:
    links = await service.get_links(filters)
    return ShortenLinksResponse(links=links)


@stat_router.get(
    '/{alias}/stats',
    response_model=ShortenLinksResponse,
    status_code=status.HTTP_200_OK,
    tags=['Links'],
)
async def get_link_stats(
    alias: str,
    service: LinkService = Depends(di.provide(LinkService)),
) -> ShortenLinksResponse:
    links = await service.get_links(LinkFilter(alias=alias, only_expired=False))
    return ShortenLinksResponse(links=links)
