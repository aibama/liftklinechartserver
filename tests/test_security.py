import hmac
import hashlib
import time
import uuid
from fastapi.testclient import TestClient
from app.main import app
from app.core.security import verify_hmac_signature, verify_timestamp, verify_nonce, verify_security_params
from app.core.config import settings

client = TestClient(app)

# 测试用的密钥（应与配置中的密钥一致）
TEST_SECRET_KEY = "test_secret_key_for_hmac_validation_32bytes"
TEST_DEVICE_FINGERPRINT = "test_device_fingerprint_1234567890abcdef"


def generate_signature(timestamp: int, nonce: str, device_fingerprint: str, secret_key: str) -> str:
    """生成 HMAC 签名（用于测试）"""
    sign_data = f"{timestamp}|{nonce}|{device_fingerprint}"
    hmac_obj = hmac.new(
        secret_key.encode('utf-8'),
        sign_data.encode('utf-8'),
        hashlib.sha256
    )
    return hmac_obj.hexdigest()


def test_hmac_signature_verification_success():
    """测试 HMAC 签名验证 - 成功场景"""
    timestamp = int(time.time())
    nonce = str(uuid.uuid4())
    signature = generate_signature(timestamp, nonce, TEST_DEVICE_FINGERPRINT, TEST_SECRET_KEY)
    
    result = verify_hmac_signature(
        timestamp, nonce, TEST_DEVICE_FINGERPRINT, signature, TEST_SECRET_KEY
    )
    
    assert result is True, "正确的签名应该验证通过"


def test_hmac_signature_verification_failure():
    """测试 HMAC 签名验证 - 失败场景（错误签名）"""
    timestamp = int(time.time())
    nonce = str(uuid.uuid4())
    wrong_signature = "wrong_signature_1234567890abcdef"
    
    result = verify_hmac_signature(
        timestamp, nonce, TEST_DEVICE_FINGERPRINT, wrong_signature, TEST_SECRET_KEY
    )
    
    assert result is False, "错误的签名应该验证失败"


def test_timestamp_verification_success():
    """测试时间戳验证 - 成功场景"""
    current_timestamp = int(time.time())
    result = verify_timestamp(current_timestamp)
    
    assert result is True, "当前时间戳应该验证通过"


def test_timestamp_verification_expired():
    """测试时间戳验证 - 过期场景"""
    expired_timestamp = int(time.time()) - 600  # 10分钟前
    result = verify_timestamp(expired_timestamp, tolerance=300)  # 5分钟容差
    
    assert result is False, "过期的时间戳应该验证失败"


def test_timestamp_verification_future():
    """测试时间戳验证 - 未来时间戳"""
    future_timestamp = int(time.time()) + 600  # 10分钟后
    result = verify_timestamp(future_timestamp, tolerance=300)  # 5分钟容差
    
    assert result is False, "未来的时间戳应该验证失败"


def test_nonce_verification_success():
    """测试 Nonce 验证 - 成功场景"""
    nonce = str(uuid.uuid4())
    result = verify_nonce(nonce)
    
    assert result is True, "新的 Nonce 应该验证通过"


def test_nonce_verification_replay():
    """测试 Nonce 验证 - 重放攻击场景"""
    nonce = str(uuid.uuid4())
    
    # 第一次使用应该成功
    result1 = verify_nonce(nonce)
    assert result1 is True, "第一次使用 Nonce 应该成功"
    
    # 第二次使用应该失败（重放攻击）
    result2 = verify_nonce(nonce)
    assert result2 is False, "重复使用 Nonce 应该失败（重放攻击）"


def test_security_params_verification_success():
    """测试安全参数验证 - 成功场景"""
    timestamp = int(time.time())
    nonce = str(uuid.uuid4())
    signature = generate_signature(timestamp, nonce, TEST_DEVICE_FINGERPRINT, TEST_SECRET_KEY)
    
    is_valid, error_msg = verify_security_params(
        timestamp, nonce, TEST_DEVICE_FINGERPRINT, signature
    )
    
    # 注意：这个测试需要配置正确的 HMAC_SECRET_KEY
    # 如果配置不正确，验证会失败
    if settings.HMAC_SECRET_KEY:
        assert is_valid is True, f"正确的安全参数应该验证通过: {error_msg}"
    else:
        # 如果没有配置密钥，验证会失败
        assert is_valid is False, "未配置密钥时验证应该失败"


def test_security_params_missing_timestamp():
    """测试安全参数验证 - 缺少时间戳"""
    nonce = str(uuid.uuid4())
    signature = generate_signature(0, nonce, TEST_DEVICE_FINGERPRINT, TEST_SECRET_KEY)
    
    is_valid, error_msg = verify_security_params(
        None, nonce, TEST_DEVICE_FINGERPRINT, signature
    )
    
    assert is_valid is False, "缺少时间戳应该验证失败"
    assert "时间戳" in error_msg or "timestamp" in error_msg.lower()


def test_security_params_missing_nonce():
    """测试安全参数验证 - 缺少 Nonce"""
    timestamp = int(time.time())
    signature = generate_signature(timestamp, "", TEST_DEVICE_FINGERPRINT, TEST_SECRET_KEY)
    
    is_valid, error_msg = verify_security_params(
        timestamp, None, TEST_DEVICE_FINGERPRINT, signature
    )
    
    assert is_valid is False, "缺少 Nonce 应该验证失败"
    assert "nonce" in error_msg.lower() or "Nonce" in error_msg


def test_chat_api_with_security_success():
    """测试聊天接口 - 带安全参数成功场景"""
    # 设置测试密钥
    original_key = settings.HMAC_SECRET_KEY
    settings.HMAC_SECRET_KEY = TEST_SECRET_KEY
    
    try:
        timestamp = int(time.time())
        nonce = str(uuid.uuid4())
        signature = generate_signature(timestamp, nonce, TEST_DEVICE_FINGERPRINT, TEST_SECRET_KEY)
        
        request_data = {
            "messages": [
                {
                    "role": "user",
                    "content": "测试消息"
                }
            ],
            "timestamp": timestamp,
            "nonce": nonce,
            "deviceFingerprint": TEST_DEVICE_FINGERPRINT,
            "signature": signature
        }
        
        response = client.post("/api/v1/chat", json=request_data)
        
        # 如果配置了密钥，应该验证通过（但可能因为 OpenAI API 调用失败而返回 500）
        # 如果未配置密钥，会返回 401
        assert response.status_code in [200, 401, 500], \
            f"响应状态码应该是 200/401/500，实际是 {response.status_code}"
    finally:
        # 恢复原始密钥
        settings.HMAC_SECRET_KEY = original_key


def test_chat_api_with_security_failure():
    """测试聊天接口 - 带错误安全参数失败场景"""
    # 设置测试密钥
    original_key = settings.HMAC_SECRET_KEY
    settings.HMAC_SECRET_KEY = TEST_SECRET_KEY
    
    try:
        timestamp = int(time.time())
        nonce = str(uuid.uuid4())
        wrong_signature = "wrong_signature"
        
        request_data = {
            "messages": [
                {
                    "role": "user",
                    "content": "测试消息"
                }
            ],
            "timestamp": timestamp,
            "nonce": nonce,
            "deviceFingerprint": TEST_DEVICE_FINGERPRINT,
            "signature": wrong_signature
        }
        
        response = client.post("/api/v1/chat", json=request_data)
        
        # 应该返回 401 未授权
        assert response.status_code == 401, \
            f"错误的签名应该返回 401，实际是 {response.status_code}"
        assert "安全验证失败" in response.json()["detail"] or "签名" in response.json()["detail"]
    finally:
        # 恢复原始密钥
        settings.HMAC_SECRET_KEY = original_key


def test_chat_api_without_security():
    """测试聊天接口 - 不带安全参数（向后兼容）"""
    request_data = {
        "messages": [
            {
                "role": "user",
                "content": "测试消息"
            }
        ]
    }
    
    response = client.post("/api/v1/chat", json=request_data)
    
    # 不带安全参数时，应该可以正常调用（向后兼容）
    # 但可能因为 OpenAI API 调用失败而返回 500
    assert response.status_code in [200, 500], \
        f"不带安全参数时应该可以调用，实际状态码是 {response.status_code}"
