from fastapi import APIRouter, HTTPException, status
from openai import OpenAI
from app.api.v1.models import ChatRequest, ChatResponse, ChatMessage
from app.core.config import settings
from app.core.security import verify_security_params

router = APIRouter()

# 模块级OpenAI客户端（懒加载，线程安全）
_client = None


def _get_client() -> OpenAI:
    """获取或创建OpenAI客户端（单例模式）"""
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
        )
    return _client


@router.post("/chat", response_model=ChatResponse)
async def chat_completion(request: ChatRequest):
    """
    聊天完成接口（非流式）
    供 Android 端调用
    支持 HMAC 签名安全验证
    """
    try:
        # 安全校验（如果提供了安全参数）
        if request.timestamp is not None or request.nonce is not None or \
           request.deviceFingerprint is not None or request.signature is not None:
            # 如果提供了部分安全参数，则要求提供全部
            is_valid, error_msg = verify_security_params(
                request.timestamp,
                request.nonce,
                request.deviceFingerprint,
                request.signature
            )
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"安全验证失败: {error_msg}"
                )
        
        # 复用OpenAI客户端
        client = _get_client()
        
        # 使用请求中的模型或默认模型
        model = request.model or settings.OPENAI_MODEL
        
        # 转换消息格式
        messages = [
            {"role": msg.role, "content": msg.content}
            for msg in request.messages
        ]
        
        # 调用 OpenAI API
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            stream=False  # 非流式
        )
        
        # 提取响应内容
        content = completion.choices[0].message.content
        
        return ChatResponse(
            success=True,
            message="操作成功",
            content=content,
            model=model
        )
        
    except HTTPException:
        # 重新抛出 HTTP 异常
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"聊天请求失败: {str(e)}"
        )

