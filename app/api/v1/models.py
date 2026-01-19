from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool = True
    message: str = "操作成功"


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    status: str
    timestamp: datetime = datetime.now()


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str  # user, assistant, system
    content: str


class ChatRequest(BaseModel):
    """聊天请求模型"""
    messages: List[ChatMessage]
    model: Optional[str] = None  # 可选，默认使用配置中的模型
    # 安全字段
    timestamp: Optional[int] = None  # 时间戳（秒）
    nonce: Optional[str] = None  # 随机 UUID
    deviceFingerprint: Optional[str] = None  # 设备指纹
    signature: Optional[str] = None  # HMAC 签名


class ChatResponse(BaseModel):
    """聊天响应模型"""
    success: bool = True
    message: str = "操作成功"
    content: Optional[str] = None
    model: Optional[str] = None

