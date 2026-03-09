from fastapi import (
    APIRouter,
    Depends,
    status,
)

from shortener.di import di
from shortener.domain.auth.schemas import (
    LoginRequest,
    TokenResponse,
    User,
    UserCreate,
)
from shortener.services.user import AuthService


router = APIRouter(prefix='/auth', tags=['Auth'])


@router.post(
    '/register',
    response_model=User,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    user_create: UserCreate,
    service: AuthService = Depends(di.provide(AuthService)),
) -> User:
    return await service.register(user_create)


@router.post(
    '/login',
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
async def login(
    credentials: LoginRequest,
    service: AuthService = Depends(di.provide(AuthService)),
) -> TokenResponse:
    return await service.login(credentials.username, credentials.password)
