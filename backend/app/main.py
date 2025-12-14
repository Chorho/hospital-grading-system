from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from . import models, database
from .routers import auth, users, questions, exams
from .config import settings  # 导入配置
from app.routers import exam_flows
from app.routers import exam_flow_exams  # 添加新的流程化考试路由

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="医院等级评审进修考核系统", version="1.0.0")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    # 开发环境允许所有来源
    allow_origins=["*"],  # 注意：生产环境不要这样配置
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由 - 修复：使用正确的路由前缀
app.include_router(auth.router, tags=["authentication"])  # 去掉 prefix="/api"，让 router 自己管理
app.include_router(users.router, prefix="/api", tags=["users"])
app.include_router(questions.router, prefix="/api", tags=["questions"])
app.include_router(exams.router, prefix="/api", tags=["exams"])
app.include_router(exam_flows.router, prefix="/api", tags=["exam-flows"])
app.include_router(exam_flow_exams.router, prefix="/api", tags=["flow-exams"])

# 添加调试路由
@app.get("/api/debug-routes")
def debug_routes():
    routes = []
    for route in app.routes:
        if hasattr(route, "methods"):
            route_info = {
                "path": getattr(route, "path", "N/A"),
                "methods": list(route.methods) if route.methods else [],
                "name": getattr(route, "name", "N/A")
            }
            routes.append(route_info)
    return {"routes": routes}

@app.get("/api/test-simple")
def test_simple():
    return {"message": "简单测试路由正常工作"}

@app.get("/")
def read_root():
    return {"message": "医院等级评审进修考核系统 API"}

@app.get("/api/system-info")
def get_system_info():
    return {
        "system_name": "医院等级评审进修考核系统",
        "version": "1.0.0",
        "description": "用于医院等级评审的进修考核系统",
        "backend_port": settings.BACKEND_PORT,
        "frontend_port": settings.FRONTEND_PORT
    }