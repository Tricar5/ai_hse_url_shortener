from abc import (
    ABC,
    abstractmethod,
)

from shortener.domain.schemas.links import LinkCreateRequest


class LinkCreateStrategy(ABC):
    @abstractmethod
    def build(
        self,
        request: LinkCreateRequest,
    ) -> LinkCreateRequest:
        raise NotImplementedError


class AnonymousLinkCreateStrategy(LinkCreateStrategy):
    """Anonymous users cannot set custom alias or expires_at."""

    def build(
        self,
        request: LinkCreateRequest,
    ) -> LinkCreateRequest:
        request.alias = None
        request.expires_at = None
        return request


class AuthenticatedLinkCreateStrategy(LinkCreateStrategy):
    """Authenticated users can set custom alias, expires_at, and are linked by user_id."""

    def build(
        self,
        request: LinkCreateRequest,
    ) -> LinkCreateRequest:
        return request
