from fastapi import (
    Request,
    status,
)
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import (
    RequestValidationError,
    ResponseValidationError,
)
from fastapi.responses import ORJSONResponse

from shortener.domain.internal.errors.exc import ServiceException
from shortener.domain.internal.errors.schemas import ErrorMessage


def error_response(
    status_code: int,
    errors: list[ErrorMessage],
) -> ORJSONResponse:
    return ORJSONResponse(
        status_code=status_code,
        content={'errors': jsonable_encoder(errors)},
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError | ResponseValidationError,
) -> ORJSONResponse:
    """Перехватчик ошибок валидации Pydantic"""
    validation_errors = [
        ErrorMessage.from_pydantic_error(error) for error in exc.errors()
    ]
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT
    if isinstance(exc, RequestValidationError):
        status_code = status.HTTP_400_BAD_REQUEST
    return error_response(
        status_code=status_code,
        errors=validation_errors,
    )


async def service_exception_handler(
    request: Request,
    exc: ServiceException,
) -> ORJSONResponse:
    """Перехватчик общих ошибок"""
    return error_response(
        status_code=exc.status_code,
        errors=[ErrorMessage(message=str(exc.message))],
    )


async def general_exception_handler(
    request: Request,
    exc: Exception,
) -> ORJSONResponse:
    """Перехватчик общих ошибок"""
    return error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        errors=[ErrorMessage(message=str(exc))],
    )
