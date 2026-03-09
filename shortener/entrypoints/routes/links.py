# flake8: noqa: WPS202
from typing import (
    Annotated,
    Optional,
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)

from shortener.db.repositories.user import UserRepository
from shortener.di import di
from shortener.domain.auth.auth import check_auth
from shortener.domain.auth.token import AuthContext
from shortener.domain.links.schemas import Link
from shortener.domain.schemas.links import (
    LinkCreateRequest,
    LinkFilter,
    ShortenLinksResponse,
    ShortenResponse,
    ShortenUrlUpdateRequest,
)
from shortener.services.link import LinkService


router = APIRouter(prefix='/links')


async def _resolve_user_id(
    auth_context: Optional[AuthContext],
    user_repo: UserRepository,
) -> Optional[int]:
    if auth_context is None:
        return None
    user = await user_repo.get_by_username(auth_context.payload.user)
    return user.id if user else None


async def _optional_caller(
    auth_context: Annotated[Optional[AuthContext], Depends(check_auth)],
    user_repo: UserRepository = Depends(di.provide(UserRepository)),
) -> Optional[int]:
    return await _resolve_user_id(auth_context, user_repo)


async def _required_caller(
    auth_context: Annotated[Optional[AuthContext], Depends(check_auth)],
    user_repo: UserRepository = Depends(di.provide(UserRepository)),
) -> int:
    if auth_context is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized'
        )
    user_id = await _resolve_user_id(auth_context, user_repo)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized'
        )
    return user_id


@router.post(
    '/shorten',
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
    tags=['Links'],
)
async def shorten_link(
    create_link: LinkCreateRequest,
    caller_id: Annotated[Optional[int], Depends(_optional_caller)],
    service: LinkService = Depends(di.provide(LinkService)),
) -> ShortenResponse:
    create_link.user_id = caller_id
    link = await service.create_link(create_link)
    return ShortenResponse(**link.model_dump())


@router.get(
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


@router.get(
    '/{alias}/stats',
    response_model=ShortenLinksResponse,
    status_code=status.HTTP_200_OK,
    tags=['Links'],
)
async def get_link_stats(
    alias: str,
    service: LinkService = Depends(di.provide(LinkService)),
) -> ShortenLinksResponse:
    links = await service.search_link(alias=alias)
    return ShortenLinksResponse(links=links)


@router.delete(
    '/{alias}',
    status_code=status.HTTP_204_NO_CONTENT,
    tags=['Links'],
)
async def delete_link(
    alias: str,
    caller_id: Annotated[int, Depends(_required_caller)],
    service: LinkService = Depends(di.provide(LinkService)),
) -> None:
    await service.delete_link(alias, caller_id=caller_id)


@router.put(
    '/{alias}',
    response_model=Link,
    tags=['Links'],
)
async def update_link(
    alias: str,
    link_update: ShortenUrlUpdateRequest,
    caller_id: Annotated[int, Depends(_required_caller)],
    service: LinkService = Depends(di.provide(LinkService)),
) -> Link:
    return await service.update_link(alias, link_update.to_entity(), caller_id=caller_id)
