# FastAPI 项目

这是一个基于 FastAPI 框架的项目模板。

## 项目结构

```
fastapi-project/
├── .vscode/          # VS Code 配置文件
├── app/              # 应用主目录
│   ├── main.py       # 应用入口
│   ├── api/          # API 路由
│   ├── core/         # 核心配置
│   └── db/           # 数据库相关
├── tests/            # 测试文件
└── requirements.txt  # 依赖文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行项目

```bash
uvicorn app.main:app --reload
```

或者使用 VS Code 的调试功能（F5）

### 3. 访问应用

- 主页面: http://localhost:8000
- Swagger 文档: http://localhost:8000/docs
- ReDoc 文档: http://localhost:8000/redoc

## 开发

### 运行测试

```bash
pytest
```

### 代码格式化

项目使用 Black 进行代码格式化，使用 isort 进行导入排序。

## 环境变量

可以创建 `.env` 文件来配置环境变量（参考 `app/core/config.py`）

