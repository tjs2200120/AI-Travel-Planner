from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings
import time
import logging

logger = logging.getLogger(__name__)

# 创建数据库引擎
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # 连接池预检查
    pool_recycle=3600,   # 连接回收时间
    echo=settings.DEBUG  # SQL 日志
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基类
Base = declarative_base()


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库（创建所有表）"""
    max_retries = 5
    retry_interval = 2  # 秒

    for attempt in range(max_retries):
        try:
            logger.info(f"尝试连接数据库（第 {attempt + 1}/{max_retries} 次）...")
            Base.metadata.create_all(bind=engine)
            logger.info("数据库初始化成功！")
            return
        except Exception as e:
            if attempt < max_retries - 1:
                logger.warning(f"数据库连接失败: {e}，{retry_interval} 秒后重试...")
                time.sleep(retry_interval)
            else:
                logger.error(f"数据库连接失败，已达到最大重试次数: {e}")
                raise
