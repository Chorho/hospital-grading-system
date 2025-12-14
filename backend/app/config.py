import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Settings:
    # 数据库配置
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:1234@localhost:5432/hospital_grading_db")
    
    # JWT 配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 应用配置
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "2024"))
    FRONTEND_PORT: int = int(os.getenv("FRONTEND_PORT", "0827"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

settings = Settings()