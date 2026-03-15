from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    Header,
    HTTPException,
    status,
)
from starlette.responses import RedirectResponse

from shortener.di import di
from shortener.services.link import LinkService
from shortener.services.link_cache import LinkCacheService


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
    x_use_cache: bool = Header(default=True),
    link_cache: LinkCacheService = Depends(lambda: di.resolve(LinkCacheService)),
    service: LinkService = Depends(lambda: di.resolve(LinkService)),
) -> RedirectResponse:
    url = None
    if x_use_cache:
        url = await link_cache.get_url(alias)
    if url is None:
        link = await service.get_link(alias)
        url = link.url
    if not url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='Link not found'
        )
    background_tasks.add_task(service.increment_click, alias)
    return RedirectResponse(url=url, status_code=status.HTTP_302_FOUND)
