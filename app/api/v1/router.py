from fastapi import APIRouter
from app.api.v1.endpoints import chat

api_router = APIRouter()

# 注册聊天路由
api_router.include_router(chat.router, tags=["chat"])

