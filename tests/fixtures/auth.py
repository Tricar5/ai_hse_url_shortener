import pytest

from shortener.domain.auth.token import (
    AuthContext,
    TokenPayload,
)


@pytest.fixture
def auth_context() -> AuthContext:
    payload = TokenPayload.model_validate({'u': 'testuser', 'i': 'url-shortener'})
    return AuthContext(payload=payload, is_admin=False)
