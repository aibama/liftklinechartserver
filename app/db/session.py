from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 数据库引擎（示例配置，可根据实际需求修改）
# engine = create_engine(
#     settings.DATABASE_URL or "sqlite:///./app.db",
#     connect_args={"check_same_thread": False} if "sqlite" in (settings.DATABASE_URL or "") else {}
# )

# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base = declarative_base()


# def get_db():
#     """获取数据库会话"""
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

