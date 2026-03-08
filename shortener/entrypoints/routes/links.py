from typing import Annotated

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    Query,
    status,
)
from fastapi.responses import RedirectResponse

from shortener.di import di
from shortener.domain.links.schemas import Link
from shortener.domain.schemas.links import (
    LinkCreateRequest,
    LinkFilter,
    ShortenLinksResponse,
    ShortenResponse,
    ShortenUrlUpdateRequest,
)
from shortener.services.link_cache_service import LinkCacheService
from shortener.services.link_service import LinkService


router = APIRouter(prefix='/links', tags=['links'])


@router.post(
    '/shorten',
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
)
async def shorten_link(
    new_link: LinkCreateRequest,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> ShortenResponse:
    link = await service.create_link(new_link.to_entity())
    return ShortenResponse(**link.model_dump())


@router.get(
    '/list',
    response_model=ShortenLinksResponse,
    status_code=status.HTTP_200_OK,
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
)
async def get_link_stats(
    alias: str,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> ShortenLinksResponse:
    links = await service.get_stats(alias=alias)
    return ShortenLinksResponse(links=links)


@router.get('/{alias}')
async def redirect_link(
    alias: str,
    background_tasks: BackgroundTasks,
    link_cache: LinkCacheService = Depends(lambda: di.get(LinkCacheService)),
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> RedirectResponse:
    url = await link_cache.get_url(alias)
    if url is None:
        link = await service.get_url(alias)
        url = link.url
    background_tasks.add_task(service.increment_click, alias)
    return RedirectResponse(url=url, status_code=status.HTTP_302_FOUND)


@router.delete('/{alias}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    alias: str,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> None:
    await service.delete_link(alias)


@router.put('/{alias}', response_model=Link)
async def update_link(
    alias: str,
    link_update: ShortenUrlUpdateRequest,
    service: LinkService = Depends(lambda: di.get(LinkService)),
) -> Link:
    return await service.update_link(alias, link_update.to_entity())
