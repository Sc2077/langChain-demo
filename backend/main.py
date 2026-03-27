"""
FastAPI 主入口
SQL 问答系统 Web 服务
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


# 创建 FastAPI 应用
app = FastAPI(
    title="SQL 问答系统 API",
    description="基于 LangChain 的智能 SQL 数据库问答系统",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 导入路由
from backend.api import auth, db, query

# 注册路由
app.include_router(auth.router)
app.include_router(db.router)
app.include_router(query.router)

# 挂载静态文件
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "SQL 问答系统 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/login")
async def login_page():
    """登录页面"""
    login_file = os.path.join(frontend_dir, "login.html")
    if os.path.exists(login_file):
        return FileResponse(login_file)
    return {"message": "登录页面不存在"}


@app.get("/app")
async def app_page():
    """主应用页面"""
    index_file = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "主页面不存在"}


if __name__ == "__main__":
    import uvicorn
    
    # 开发服务器配置
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )