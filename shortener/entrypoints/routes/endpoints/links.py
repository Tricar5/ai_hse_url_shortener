# flake8: noqa: WPS202
from typing import (
    Annotated,
    Optional,
)

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from shortener.db.repositories.user import UserRepository
from shortener.di import di
from shortener.domain.auth.auth import check_auth
from shortener.domain.auth.schemas import User
from shortener.domain.auth.token import AuthContext
from shortener.domain.links.schemas import Link
from shortener.domain.schemas.links import (
    LinkCreateRequest,
    ShortenResponse,
    ShortenUrlUpdateRequest,
)
from shortener.services.link import LinkService


router = APIRouter(prefix='/links')


async def _resolve_user_context(
    auth_context: Annotated[Optional[AuthContext], Depends(check_auth)],
    user_repo: UserRepository = Depends(di.provide(UserRepository)),
) -> Optional[User]:
    if auth_context is None:
        return None
    user = await user_repo.get_by_username(auth_context.payload.user)
    if user is None:
        return None
    return user


async def _require_user(
    user: Annotated[Optional[User], Depends(_resolve_user_context)],
) -> User:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Unauthorized',
        )
    return user


@router.post(
    '/shorten',
    response_model=ShortenResponse,
    status_code=status.HTTP_201_CREATED,
    tags=['Links'],
)
async def shorten_link(
    create_link: LinkCreateRequest,
    user: Annotated[Optional[User], Depends(_resolve_user_context)],
    service: LinkService = Depends(di.provide(LinkService)),
) -> ShortenResponse:
    link = await service.create_link(create_link, user)
    return ShortenResponse(**link.model_dump())


@router.delete(
    '/{alias}',
    status_code=status.HTTP_204_NO_CONTENT,
    tags=['Links'],
)
async def delete_link(
    alias: str,
    user: Annotated[User, Depends(_require_user)],
    service: LinkService = Depends(di.provide(LinkService)),
) -> None:
    await service.delete_link(alias, user=user)


@router.put(
    '/{alias}',
    response_model=Link,
    tags=['Links'],
)
async def update_link(
    alias: str,
    link_update: ShortenUrlUpdateRequest,
    user: Annotated[User, Depends(_require_user)],
    service: LinkService = Depends(di.provide(LinkService)),
) -> Link:
    return await service.update_link(alias, link_update.to_entity(), user)
