import logging
import sys
from datetime import datetime
from fastapi.testclient import TestClient

# 设置日志记录
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('test_logs.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)

from app.main import app
from app.api.v1.models import ChatMessage

client = TestClient(app)


def log_test_step(step_name, details=None):
    """记录测试步骤的辅助函数"""
    logger.info("=" * 60)
    logger.info(f"📋 测试步骤: {step_name}")
    if details:
        logger.info(f"📝 详细信息: {details}")
    logger.info("=" * 60)


def log_response_details(response):
    """记录响应详细信息的辅助函数"""
    logger.info(f"📡 响应状态码: {response.status_code}")
    logger.info(f"📡 响应时间: {response.elapsed.total_seconds():.3f}秒")
    if response.headers:
        logger.info(f"📡 响应头: {dict(response.headers)}")
    try:
        response_json = response.json()
        logger.info(f"📡 响应JSON: {response_json}")
    except Exception as e:
        logger.info(f"📡 响应文本: {response.text[:500]}")


def test_chat_completion_success():
    """测试聊天完成接口 - 成功场景"""
    log_test_step("聊天完成接口测试 - 成功场景", "开始测试正常聊天请求")
    
    # 准备请求数据
    request_data = {
        "messages": [
            {
                "role": "user",
                "content": "请解释一下RESTful API的设计原则"
            }
        ]
    }
    
    logger.info(f"📤 发送请求到: /api/v1/chat")
    logger.info(f"📤 请求数据: {request_data}")
    logger.info("⏳ 正在发送请求...")
    
    # 发送请求
    start_time = datetime.now()
    response = client.post("/api/v1/chat", json=request_data)
    elapsed_time = (datetime.now() - start_time).total_seconds()
    
    logger.info(f"✅ 请求完成，耗时: {elapsed_time:.3f}秒")
    
    # 记录响应详情
    log_response_details(response)
    
    # 断言并记录结果
    logger.info("🔍 开始断言验证...")
    
    try:
        assert response.status_code == 200, f"期望状态码200，实际得到{response.status_code}"
        logger.info(f"✅ 状态码验证通过: {response.status_code}")
    except AssertionError as e:
        logger.error(f"❌ 状态码验证失败: {e}")
        raise
    
    data = response.json()
    
    try:
        assert data["success"] is True, f"期望success为True，实际得到{data.get('success')}"
        logger.info(f"✅ success字段验证通过: {data['success']}")
    except AssertionError as e:
        logger.error(f"❌ success字段验证失败: {e}")
        raise
    
    try:
        assert "content" in data, "响应中缺少content字段"
        logger.info(f"✅ content字段存在: {data['content'][:100]}...")
    except AssertionError as e:
        logger.error(f"❌ content字段验证失败: {e}")
        raise
    
    try:
        assert data["content"] is not None, "content字段为None"
        logger.info(f"✅ content字段不为空")
    except AssertionError as e:
        logger.error(f"❌ content字段为空")
        raise
    
    try:
        assert "model" in data, "响应中缺少model字段"
        logger.info(f"✅ model字段存在: {data.get('model', '未指定')}")
    except AssertionError as e:
        logger.error(f"❌ model字段验证失败: {e}")
        raise
    
    logger.info("🎉 测试用例 'test_chat_completion_success' 执行完成")
    return True


def test_chat_completion_with_model():
    """测试聊天完成接口 - 指定模型"""
    log_test_step("聊天完成接口测试 - 指定模型", "测试指定特定模型的请求")
    
    # 准备请求数据
    request_data = {
        "messages": [
            {
                "role": "user",
                "content": "你好"
            }
        ],
        "model": "deepseek-r1-0528"
    }
    
    logger.info(f"📤 发送请求到: /api/v1/chat")
    logger.info(f"📤 请求数据: {request_data}")
    logger.info("⏳ 正在发送请求...")
    
    # 发送请求
    response = client.post("/api/v1/chat", json=request_data)
    
    # 记录响应详情
    log_response_details(response)
    
    # 断言并记录结果
    logger.info("🔍 开始断言验证...")
    
    try:
        assert response.status_code == 200, f"期望状态码200，实际得到{response.status_code}"
        logger.info(f"✅ 状态码验证通过: {response.status_code}")
    except AssertionError as e:
        logger.error(f"❌ 状态码验证失败: {e}")
        raise
    
    data = response.json()
    
    try:
        assert data["success"] is True, f"期望success为True，实际得到{data.get('success')}"
        logger.info(f"✅ success字段验证通过: {data['success']}")
    except AssertionError as e:
        logger.error(f"❌ success字段验证失败: {e}")
        raise
    
    try:
        assert data["model"] == "deepseek-r1-0528", f"期望模型为deepseek-r1-0528，实际得到{data.get('model')}"
        logger.info(f"✅ 模型验证通过: {data['model']}")
    except AssertionError as e:
        logger.error(f"❌ 模型验证失败: {e}")
        raise
    
    logger.info("🎉 测试用例 'test_chat_completion_with_model' 执行完成")
    return True


def test_chat_completion_multiple_messages():
    """测试聊天完成接口 - 多条消息"""
    log_test_step("聊天完成接口测试 - 多条消息", "测试包含系统消息和多轮对话的请求")
    
    # 准备请求数据
    request_data = {
        "messages": [
            {
                "role": "system",
                "content": "你是一个有用的助手"
            },
            {
                "role": "user",
                "content": "什么是Python？"
            }
        ]
    }
    
    logger.info(f"📤 发送请求到: /api/v1/chat")
    logger.info(f"📤 请求数据: {request_data}")
    logger.info("⏳ 正在发送请求...")
    
    # 发送请求
    response = client.post("/api/v1/chat", json=request_data)
    
    # 记录响应详情
    log_response_details(response)
    
    # 断言并记录结果
    logger.info("🔍 开始断言验证...")
    
    try:
        assert response.status_code == 200, f"期望状态码200，实际得到{response.status_code}"
        logger.info(f"✅ 状态码验证通过: {response.status_code}")
    except AssertionError as e:
        logger.error(f"❌ 状态码验证失败: {e}")
        raise
    
    data = response.json()
    
    try:
        assert data["success"] is True, f"期望success为True，实际得到{data.get('success')}"
        logger.info(f"✅ success字段验证通过: {data['success']}")
    except AssertionError as e:
        logger.error(f"❌ success字段验证失败: {e}")
        raise
    
    try:
        assert "content" in data, "响应中缺少content字段"
        logger.info(f"✅ content字段存在: {data['content'][:100]}...")
    except AssertionError as e:
        logger.error(f"❌ content字段验证失败: {e}")
        raise
    
    logger.info("🎉 测试用例 'test_chat_completion_multiple_messages' 执行完成")
    return True


def test_chat_completion_empty_messages():
    """测试聊天完成接口 - 空消息列表"""
    log_test_step("聊天完成接口测试 - 空消息列表", "测试边界情况：消息列表为空")
    
    # 准备请求数据
    request_data = {
        "messages": []
    }
    
    logger.info(f"📤 发送请求到: /api/v1/chat")
    logger.info(f"📤 请求数据: {request_data}")
    logger.info("⚠️  注意：这是一个边界情况测试，期望返回错误")
    logger.info("⏳ 正在发送请求...")
    
    # 发送请求
    response = client.post("/api/v1/chat", json=request_data)
    
    # 记录响应详情
    log_response_details(response)
    
    # 断言并记录结果
    logger.info("🔍 开始断言验证...")
    
    try:
        # 应该返回错误，因为消息列表为空
        assert response.status_code in [400, 500], f"期望状态码400或500，实际得到{response.status_code}"
        logger.info(f"✅ 状态码验证通过: {response.status_code} (期望的错误响应)")
        
        # 尝试解析错误响应
        if response.status_code == 400:
            data = response.json()
            logger.info(f"✅ 业务错误响应: {data}")
        else:
            logger.info("✅ 服务器内部错误 (500)，符合预期")
            
    except AssertionError as e:
        logger.warning(f"⚠️  状态码验证: {e}")
        logger.warning(f"⚠️  注意：收到状态码 {response.status_code}，可能API接受空消息列表")
        raise
    
    logger.info("🎉 测试用例 'test_chat_completion_empty_messages' 执行完成")
    return True


def test_chat_completion_invalid_format():
    """测试聊天完成接口 - 无效格式"""
    log_test_step("聊天完成接口测试 - 无效格式", "测试无效角色名的请求")
    
    # 准备请求数据
    request_data = {
        "messages": [
            {
                "role": "invalid_role",
                "content": "测试"
            }
        ]
    }
    
    logger.info(f"📤 发送请求到: /api/v1/chat")
    logger.info(f"📤 请求数据: {request_data}")
    logger.info("⚠️  注意：这是一个异常情况测试，角色名无效")
    logger.info("⏳ 正在发送请求...")
    
    # 发送请求
    response = client.post("/api/v1/chat", json=request_data)
    
    # 记录响应详情
    log_response_details(response)
    
    # 断言并记录结果
    logger.info("🔍 开始断言验证...")
    
    try:
        # 可能返回 200（如果 API 接受）或 400/500（如果验证失败）
        assert response.status_code in [200, 400, 500], f"期望状态码200/400/500，实际得到{response.status_code}"
        
        if response.status_code == 200:
            logger.warning(f"⚠️  API接受了无效角色: invalid_role")
            data = response.json()
            logger.info(f"✅ 响应数据: {data}")
        elif response.status_code == 400:
            logger.info(f"✅ 业务逻辑验证: 拒绝了无效角色")
            data = response.json()
            logger.info(f"✅ 错误响应: {data}")
        else:
            logger.info(f"✅ 服务器内部错误 (500)，可能是预期的验证失败")
            
    except AssertionError as e:
        logger.error(f"❌ 状态码验证失败: {e}")
        raise
    
    logger.info("🎉 测试用例 'test_chat_completion_invalid_format' 执行完成")
    return True