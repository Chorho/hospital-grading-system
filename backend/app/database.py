from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .config import settings  # 导入配置

# 使用配置中的数据库URL
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()