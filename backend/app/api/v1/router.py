from fastapi import APIRouter

from app.api.v1.endpoints import admin, assessments, assistant, auth, courses, learning

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(courses.router)
api_router.include_router(assessments.router)
api_router.include_router(learning.router)
api_router.include_router(assistant.router)
api_router.include_router(admin.router)
