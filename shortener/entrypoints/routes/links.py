from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Query,
    status,
)

from shortener.di import di
from shortener.domain.links.schemas import Link
from shortener.domain.schemas.links import (
    LinkCreateRequest,
    LinkFilter,
    ShortenLinksResponse,
    ShortenResponse,
    ShortenUrlUpdateRequest,
)
from shortener.services.link_service import LinkService


router = APIRouter(
    prefix='/links',
)


@router.post(
    '/shorten',
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
    tags=['Links'],
)
async def shorten_link(
    new_link: LinkCreateRequest,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> ShortenResponse:
    link = await service.create_link(new_link.to_entity())
    return ShortenResponse(**link.model_dump())


@router.get(
    '/search',
    response_model=ShortenLinksResponse,
    status_code=status.HTTP_200_OK,
    tags=['Links'],
)
async def get_links(
    filters: Annotated[LinkFilter, Query()],
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> ShortenLinksResponse:
    links = await service.get_links(filters)
    return ShortenLinksResponse(links=links)


@router.get(
    '/{alias}/stats',
    response_model=ShortenLinksResponse,
    status_code=status.HTTP_200_OK,
    tags=['Links'],
)
async def get_link_stats(
    alias: str,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> ShortenLinksResponse:
    links = await service.get_stats(alias=alias)
    return ShortenLinksResponse(links=links)


@router.delete(
    '/{alias}',
    status_code=status.HTTP_204_NO_CONTENT,
    tags=['Links'],
)
async def delete_link(
    alias: str,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> None:
    await service.delete_link(alias)


@router.put(
    '/{alias}',
    response_model=Link,
    tags=['Links'],
)
async def update_link(
    alias: str,
    link_update: ShortenUrlUpdateRequest,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> Link:
    return await service.update_link(alias, link_update.to_entity())
