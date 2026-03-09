import hashlib
import hmac
import os
from logging import getLogger
from typing import Optional

from fastapi import status
from jose import (
    constants,
    jwt,
)

from shortener.db.repositories.user import UserRepository
from shortener.domain.auth.schemas import (
    TokenResponse,
    User,
    UserCreate,
    UserInsert,
)
from shortener.domain.auth.token import (
    AdminUsers,
    TokenPayload,
)
from shortener.domain.internal.errors.exc import ServiceException
from shortener.settings import AuthConfig


logger = getLogger(__name__)

_HASH_ITERATIONS = 260_000
_RANDOM_NUM = 16


class UnauthorizedException(Exception):
    status_code = status.HTTP_401_UNAUTHORIZED
    message = 'Invalid credentials'


class AuthService:
    UNAUTHORIZED = UnauthorizedException

    def __init__(self, config: AuthConfig, user_repo: UserRepository) -> None:
        self._pub_key = config.auth_public_key
        self._private_key = config.auth_private_key
        self._user_repo = user_repo

    async def register(self, user_create: UserCreate) -> User:
        existing = await self._user_repo.get_by_username(user_create.username)
        if existing is not None:
            raise ServiceException(
                status_code=status.HTTP_409_CONFLICT,
                message=f"Username '{user_create.username}' is already taken",
            )
        hashed = self._hash_password(user_create.password)
        user_insert = UserInsert(username=user_create.username, hashed_password=hashed)
        return await self._user_repo.create(obj_in=user_insert)

    async def login(self, username: str, password: str) -> TokenResponse:
        user = await self._user_repo.get_by_username(username)
        if user is None or not self._verify_password(password, user.hashed_password):
            raise ServiceException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                message='Invalid username or password',
            )
        token = self._issue_token(username)
        return TokenResponse(access_token=token)

    def validate_token(self, token: Optional[str]) -> TokenPayload:
        if not token:
            raise self.UNAUTHORIZED
        clear_token = token.replace('Bearer ', '').strip()
        return self._decode_token(clear_token)

    def is_admin(self, token_payload: TokenPayload) -> bool:
        try:
            AdminUsers(token_payload.user)
            return True
        except ValueError:  # noqa: WPS329
            return False

    def _issue_token(self, username: str) -> str:
        payload = {'u': username, 'i': 'url-shortener'}
        return jwt.encode(
            payload,
            key=self._private_key,
            algorithm=constants.ALGORITHMS.RS256,
        )

    def _decode_token(self, token: str) -> TokenPayload:
        try:
            payload = jwt.decode(
                token,
                key=self._pub_key,
                algorithms=[constants.ALGORITHMS.RS256],
            )
            return TokenPayload.model_validate(payload)
        except Exception as exc:
            logger.exception('Malformed token')
            raise self.UNAUTHORIZED from exc

    def _hash_password(self, password: str) -> str:
        salt = os.urandom(_RANDOM_NUM).hex()
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt.encode(),
            _HASH_ITERATIONS,
        )
        return f'{salt}${key.hex()}'

    def _verify_password(self, password: str, hashed: str) -> bool:
        try:
            salt, stored_key = hashed.split('$', 1)
        except ValueError:
            return False
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt.encode(),
            _HASH_ITERATIONS,
        )
        return hmac.compare_digest(key.hex(), stored_key)
