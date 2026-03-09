from typing import Optional


class ServiceException(Exception):
    status_code: int
    message: str

    def __init__(
        self,
        status_code: Optional[int] = None,
        message: Optional[str] = None,
    ) -> None:
        self.status_code = status_code or self.status_code
        self.message = message or self.message


class LinkNotFoundException(ServiceException):
    status_code = 404
    message = 'Link not found for alias: {}'

    def __init__(self, alias: str) -> None:
        super().__init__(
            status_code=self.status_code,
            message=self.message.format(alias),
        )


class ForbiddenException(ServiceException):
    status_code = 403
    message = 'You do not have permission to modify this link'
