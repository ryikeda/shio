from fastapi import APIRouter

from app.api.routes import auth, household

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(household.router)

# Further resource routers are added as each milestone lands (recipes, pantry, weeks, ...).
