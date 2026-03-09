from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
)
from starlette import status
from starlette.responses import RedirectResponse

from shortener.di import di
from shortener.services.link_cache_service import LinkCacheService
from shortener.services.link_service import LinkService


proxy_router = APIRouter(
    prefix='/links',
    tags=['Link Proxy'],
)


@proxy_router.get(
    '/{alias}',
)
async def redirect_link(
    alias: str,
    background_tasks: BackgroundTasks,
    link_cache: LinkCacheService = Depends(lambda: di.resolve(LinkCacheService)),
    service: LinkService = Depends(lambda: di.resolve(LinkService)),
) -> RedirectResponse:
    url = await link_cache.get_url(alias)
    if url is None:
        link = await service.get_url(alias)
        url = link.url
    background_tasks.add_task(service.increment_click, alias)
    return RedirectResponse(url=url, status_code=status.HTTP_302_FOUND)
