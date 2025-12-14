from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import auth, schemas, database, models

router = APIRouter(prefix="/api", tags=["authentication"])  # 在这里设置前缀

@router.post("/auth/token", response_model=schemas.Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(database.get_db)
):
    print(f"收到登录请求 - 用户名: {form_data.username}")
    
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        print("认证失败：用户名或密码错误")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    print(f"用户 {user.username} 登录成功，生成token")
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/auth/change-password")
async def change_password(
    current_password: str,
    new_password: str,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(database.get_db)
):
    if not auth.verify_password(current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="当前密码错误")
    
    current_user.hashed_password = auth.get_password_hash(new_password)
    db.commit()
    return {"message": "密码修改成功"}

# 添加测试路由
@router.post("/auth/test-login")
async def test_login(
    username: str,
    password: str,
    db: Session = Depends(database.get_db)
):
    """测试登录接口，返回JSON格式"""
    user = auth.authenticate_user(db, username, password)
    if not user:
        return {"success": False, "message": "用户名或密码错误"}
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {
        "success": True,
        "message": "登录成功",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "username": user.username,
            "full_name": user.full_name,
            "is_admin": user.is_admin
        }
    }