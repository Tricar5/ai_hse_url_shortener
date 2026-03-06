from fastapi import APIRouter

from shortener.entrypoints.routes.endpoints.links import router as links_router


api_router = APIRouter()
api_router.include_router(links_router, prefix='/links', tags=['links'])
