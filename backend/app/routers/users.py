from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional  # 添加 Optional 导入
from .. import schemas, database, auth, models

router = APIRouter(tags=["users"])

# 修改所有路由路径，添加 /users 前缀
@router.post("/users", response_model=schemas.User)  # 改为 /users
def create_user(
    user: schemas.UserCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """创建用户"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password,
        is_admin=user.is_admin
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/users", response_model=List[schemas.User])  # 改为 /users
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取用户列表"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    users = db.query(models.User).offset(skip).limit(limit).all()
    return users

@router.get("/users/me", response_model=schemas.User)  # 改为 /users/me
async def read_users_me(current_user: models.User = Depends(auth.get_current_active_user)):
    """获取当前用户信息"""
    return current_user

@router.put("/users/{user_id}", response_model=schemas.User)  # 改为 /users/{user_id}
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """更新用户信息"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 更新用户信息
    if user_update.username and user_update.username != db_user.username:
        existing_user = db.query(models.User).filter(
            models.User.username == user_update.username,
            models.User.id != user_id
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="用户名已存在")
        db_user.username = user_update.username
    
    if user_update.email is not None:
        db_user.email = user_update.email
    if user_update.full_name is not None:
        db_user.full_name = user_update.full_name
    if user_update.is_admin is not None:
        db_user.is_admin = user_update.is_admin
    if user_update.is_active is not None:
        db_user.is_active = user_update.is_active
    
    # 如果有密码且不为空，更新密码
    if user_update.password:
        db_user.hashed_password = auth.get_password_hash(user_update.password)
    
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/users/", response_model=List[schemas.User])
def get_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    """获取用户列表 - 仅管理员可用"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="权限不足")
    
    users = db.query(models.User).offset(skip).limit(limit).all()
    return users