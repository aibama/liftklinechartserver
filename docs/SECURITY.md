# API 安全验证说明

## 概述

服务器端实现了与 Android 客户端对应的 HMAC 签名安全验证机制，用于防止 API 被未授权访问和重放攻击。

## 安全机制

### 1. HMAC-SHA256 签名验证
- 客户端使用 KeyStore 中的密钥生成签名
- 服务器端使用配置的密钥验证签名
- 签名数据格式：`时间戳|Nonce|设备指纹`

### 2. 时间戳验证
- 防止重放攻击
- 默认容差：5分钟（300秒）
- 可配置：`HMAC_TIMESTAMP_TOLERANCE`

### 3. Nonce 验证
- 防止重放攻击
- 每个 Nonce 只能使用一次
- 使用内存缓存存储已使用的 Nonce（生产环境建议使用 Redis）

## 配置

### 环境变量配置

在 `.env` 文件中配置：

```env
# HMAC 签名密钥（必须与客户端 KeyStore 中的密钥一致）
HMAC_SECRET_KEY=your_secret_key_here_32bytes_or_more

# 时间戳容差（秒），默认 300（5分钟）
HMAC_TIMESTAMP_TOLERANCE=300
```

### 配置说明

- `HMAC_SECRET_KEY`: HMAC 签名密钥，必须与 Android 客户端 KeyStore 中存储的密钥完全一致
- `HMAC_TIMESTAMP_TOLERANCE`: 时间戳容差，超过此时间差的请求将被拒绝

## API 使用

### 请求格式

```json
{
  "messages": [
    {
      "role": "user",
      "content": "你好"
    }
  ],
  "model": "deepseek-r1-0528",
  "timestamp": 1704067200,
  "nonce": "550e8400-e29b-41d4-a716-446655440000",
  "deviceFingerprint": "device_fingerprint_hash",
  "signature": "hmac_signature_hex_string"
}
```

### 安全字段说明

- `timestamp`: Unix 时间戳（秒），必须与服务器时间差在容差范围内
- `nonce`: 随机 UUID，每个请求必须唯一
- `deviceFingerprint`: 设备指纹（SHA-256 哈希值）
- `signature`: HMAC-SHA256 签名（十六进制字符串）

### 签名生成算法

```python
import hmac
import hashlib

# 签名数据格式：时间戳|Nonce|设备指纹
sign_data = f"{timestamp}|{nonce}|{device_fingerprint}"

# 计算 HMAC-SHA256
hmac_obj = hmac.new(
    secret_key.encode('utf-8'),
    sign_data.encode('utf-8'),
    hashlib.sha256
)
signature = hmac_obj.hexdigest()
```

## 向后兼容

如果请求中不包含安全字段（timestamp、nonce、deviceFingerprint、signature），API 仍然可以正常调用，保持向后兼容。

如果请求中包含了部分安全字段，则要求提供全部安全字段，否则验证失败。

## 错误响应

### 401 Unauthorized

当安全验证失败时，返回 401 状态码：

```json
{
  "detail": "安全验证失败: 签名验证失败"
}
```

可能的错误信息：
- `缺少时间戳参数`
- `缺少 Nonce 参数`
- `缺少设备指纹参数`
- `缺少签名参数`
- `时间戳无效或已过期`
- `Nonce 已使用过（可能是重放攻击）`
- `签名验证失败`

## 测试

运行安全验证测试：

```bash
pytest tests/test_security.py -v
```

## 生产环境建议

1. **密钥管理**：
   - 使用环境变量或密钥管理服务（如 AWS Secrets Manager、Azure Key Vault）
   - 定期轮换密钥

2. **Nonce 存储**：
   - 使用 Redis 等分布式缓存存储 Nonce
   - 设置合理的过期时间（建议与时间戳容差一致）

3. **监控和日志**：
   - 记录所有验证失败的请求
   - 监控异常访问模式

4. **性能优化**：
   - 考虑使用缓存减少重复计算
   - 使用异步处理提高并发性能
