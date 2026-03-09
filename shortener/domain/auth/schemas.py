import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=64)  # noqa: WPS432
    password: str = Field(min_length=6)


class UserInsert(BaseModel):
    username: str
    hashed_password: str


class User(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    hashed_password: str
    created_at: datetime.datetime
    updated_at: datetime.datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = 'bearer'


class LoginRequest(BaseModel):
    username: str
    password: str
