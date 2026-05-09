from fastapi import APIRouter

from app.api.routes import auth, catalog, dashboard, flows

api_router = APIRouter(prefix="/api")
api_router.include_router(auth.router)
api_router.include_router(catalog.router)
api_router.include_router(flows.router)
api_router.include_router(dashboard.router)

