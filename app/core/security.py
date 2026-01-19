import hmac
import hashlib
import time
from datetime import datetime, timedelta
from typing import Optional, Set
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Nonce 缓存（用于防重放攻击，实际生产环境应使用 Redis 等）
_nonce_cache: Set[str] = set()
_nonce_cache_max_size = 10000


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """获取密码哈希值"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY or "secret", algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """解码访问令牌"""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY or "secret", algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def verify_hmac_signature(
    timestamp: int,
    nonce: str,
    device_fingerprint: str,
    signature: str,
    secret_key: Optional[str] = None
) -> bool:
    """
    验证 HMAC-SHA256 签名
    
    Args:
        timestamp: 时间戳
        nonce: 随机字符串
        device_fingerprint: 设备指纹
        signature: 客户端提供的签名（十六进制字符串）
        secret_key: HMAC 密钥（如果为 None，则使用配置中的密钥）
    
    Returns:
        bool: 签名是否有效
    """
    if not secret_key:
        secret_key = settings.HMAC_SECRET_KEY
    
    if not secret_key:
        return False
    
    # 构建签名数据：时间戳|Nonce|设备指纹
    sign_data = f"{timestamp}|{nonce}|{device_fingerprint}"
    
    # 计算 HMAC-SHA256
    hmac_obj = hmac.new(
        secret_key.encode('utf-8'),
        sign_data.encode('utf-8'),
        hashlib.sha256
    )
    expected_signature = hmac_obj.hexdigest()
    
    # 比较签名（使用安全的比较方法防止时序攻击）
    return hmac.compare_digest(expected_signature.lower(), signature.lower())


def verify_timestamp(timestamp: int, tolerance: Optional[int] = None) -> bool:
    """
    验证时间戳是否在有效范围内（防止重放攻击）
    
    Args:
        timestamp: 客户端提供的时间戳（秒）
        tolerance: 时间容差（秒），如果为 None 则使用配置中的值
    
    Returns:
        bool: 时间戳是否有效
    """
    if tolerance is None:
        tolerance = settings.HMAC_TIMESTAMP_TOLERANCE
    
    current_time = int(time.time())
    time_diff = abs(current_time - timestamp)
    
    return time_diff <= tolerance


def verify_nonce(nonce: str) -> bool:
    """
    验证 Nonce 是否已使用过（防止重放攻击）
    
    Args:
        nonce: 客户端提供的随机字符串
    
    Returns:
        bool: Nonce 是否有效（True 表示未使用过，有效）
    """
    global _nonce_cache
    
    # 如果 Nonce 已存在，说明是重放攻击
    if nonce in _nonce_cache:
        return False
    
    # 添加到缓存
    _nonce_cache.add(nonce)
    
    # 限制缓存大小，防止内存溢出
    if len(_nonce_cache) > _nonce_cache_max_size:
        # 简单清理：清空一半（实际生产环境应使用 LRU 缓存）
        _nonce_cache = set(list(_nonce_cache)[_nonce_cache_max_size // 2:])
    
    return True


def verify_security_params(
    timestamp: Optional[int],
    nonce: Optional[str],
    device_fingerprint: Optional[str],
    signature: Optional[str]
) -> tuple[bool, Optional[str]]:
    """
    验证安全参数
    
    Args:
        timestamp: 时间戳
        nonce: 随机字符串
        device_fingerprint: 设备指纹
        signature: HMAC 签名
    
    Returns:
        tuple[bool, Optional[str]]: (是否有效, 错误信息)
    """
    # 检查必需参数
    if timestamp is None:
        return False, "缺少时间戳参数"
    if nonce is None:
        return False, "缺少 Nonce 参数"
    if device_fingerprint is None:
        return False, "缺少设备指纹参数"
    if signature is None:
        return False, "缺少签名参数"
    
    # 验证时间戳
    if not verify_timestamp(timestamp):
        return False, "时间戳无效或已过期"
    
    # 验证 Nonce
    if not verify_nonce(nonce):
        return False, "Nonce 已使用过（可能是重放攻击）"
    
    # 验证签名（使用配置中的密钥）
    if not verify_hmac_signature_with_config(timestamp, nonce, device_fingerprint, signature):
        return False, "签名验证失败"
    
    return True, None

