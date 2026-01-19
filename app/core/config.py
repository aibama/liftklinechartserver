from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    # 应用基础配置
    APP_NAME: str = "FastAPI Project"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # 数据库配置（示例）
    DATABASE_URL: Optional[str] = None
    
    # 安全配置
    SECRET_KEY: Optional[str] = None
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # HMAC 签名配置
    HMAC_SECRET_KEY: Optional[str] = None  # HMAC 密钥（应与客户端 KeyStore 中的密钥一致）
    HMAC_TIMESTAMP_TOLERANCE: int = 300  # 时间戳容差（秒），默认5分钟
    
    # OpenAI 配置（腾讯云）
    OPENAI_API_KEY: str = "sk-ZBt28k3X3NWrTkVAVGYt1XKqpiSwotHav4qxogIgVGRoHtku"
    OPENAI_BASE_URL: str = "https://api.lkeap.cloud.tencent.com/v1"
    OPENAI_MODEL: str = "deepseek-r1-0528"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

