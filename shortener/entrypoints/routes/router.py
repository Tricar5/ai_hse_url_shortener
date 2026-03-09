from fastapi import APIRouter

from shortener.entrypoints.routes.endpoints.auth import router as auth_router
from shortener.entrypoints.routes.endpoints.link_stats import stat_router
from shortener.entrypoints.routes.endpoints.links import router as links_router
from shortener.entrypoints.routes.endpoints.proxy import proxy_router


api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(links_router)
api_router.include_router(stat_router)
# Important: Proxy router must be the last in chain of inclusion
api_router.include_router(proxy_router)
