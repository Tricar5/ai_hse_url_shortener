class ServiceException(Exception):
    status_code: int
    message: str

    def __init__(
        self,
        status_code: int,
        message: str,
    ) -> None:
        self.status_code = status_code
        self.message = message


class LinkNotFoundException(ServiceException):
    status_code = 404
    message = 'Link not found for alias: {}'

    def __init__(self, alias: str) -> None:
        super().__init__(
            status_code=self.status_code,
            message=self.message.format(alias),
        )
