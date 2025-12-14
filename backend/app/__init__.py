#!/usr/bin/env python3
"""
初始化数据库和测试用户
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.append(str(Path(__file__).parent))

from app.database import engine, SessionLocal
from app.models import Base, User
from app.auth import get_password_hash

def init_database():
    """重新初始化数据库表（开发环境用）"""
    print("重新创建数据库表...")
    
    # 先删除所有表
    Base.metadata.drop_all(bind=engine)
    print("✅ 已删除旧表")
    
    # 重新创建所有表
    Base.metadata.create_all(bind=engine)
    print("✅ 已创建新表（包含所有最新字段）")

def create_test_users():
    """创建测试用户"""
    db = SessionLocal()
    
    try:
        print("创建测试用户...")
        
        # 创建管理员用户
        admin_user = User(
            username="admin",
            email="admin@hospital.com",
            hashed_password=get_password_hash("admin123"),
            full_name="系统管理员",
            is_active=True,
            is_admin=True
        )
        db.add(admin_user)
        
        # 创建普通用户
        normal_user = User(
            username="user1",
            email="user1@hospital.com",
            hashed_password=get_password_hash("user123"),
            full_name="普通用户",
            is_active=True,
            is_admin=False
        )
        db.add(normal_user)
        
        db.commit()
        print("✅ 测试用户创建完成")
        print("管理员账号: admin / admin123")
        print("普通用户账号: user1 / user123")
        
    except Exception as e:
        db.rollback()
        print(f"❌ 创建用户失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print("🏥 重新初始化医院等级评审系统数据库")
    print("=" * 50)
    
    init_database()
    create_test_users()
    
    print("\n🎉 数据库重新初始化完成！")
    print("现在可以启动后端服务，字段问题已解决。")