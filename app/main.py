"""
FastAPI 主应用文件
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from loguru import logger
import sys

from app.config import settings
from app.database import db
from app.redis_client import redis_client
from app.startup import load_configs_to_redis
from app.middleware import (
    logging_middleware,
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)


# 配置日志
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    logger.info("🚀 应用启动中...")
    
    # 连接数据库（允许失败，但会记录错误）
    try:
        await db.connect()
        logger.info("✅ 数据库连接成功")
    except Exception as e:
        logger.error(f"❌ 数据库连接失败: {e}")
        logger.warning("⚠️ 应用将继续启动，但数据库相关功能将不可用")
    
    # 连接 Redis（允许失败，有降级策略）
    try:
        await redis_client.connect()
        if redis_client.is_connected():
            logger.info("✅ Redis 连接成功")
            # 加载配置到 Redis
            try:
                await load_configs_to_redis()
            except Exception as e:
                logger.warning(f"⚠️ 加载配置到 Redis 失败: {e}")
        else:
            logger.warning("⚠️ Redis 未连接，将降级到数据库查询")
    except Exception as e:
        logger.warning(f"⚠️ Redis 连接失败: {e}，将降级到数据库查询")
    
    logger.info("✅ 应用启动完成")
    
    yield
    
    # 关闭时执行
    logger.info("🛑 应用关闭中...")
    try:
        await db.disconnect()
    except:
        pass
    try:
        await redis_client.disconnect()
    except:
        pass
    logger.info("✅ 应用已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="文案生成应用后端 API",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加请求日志中间件
app.middleware("http")(logging_middleware)

# 注册异常处理器
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


# ==================== 健康检查端点 ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用 {settings.APP_NAME} API",
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    health_status = {
        "status": "healthy",
        "database": "unknown",
        "redis": "unknown"
    }
    
    # 检查数据库连接（Supabase 需要查询实际表）
    try:
        # 尝试查询用户表来验证连接
        result = await db.fetch("""
            SELECT id
            FROM users
            LIMIT 1
        """)
        health_status["database"] = "connected"
    except Exception as e:
        # 如果 users 表不存在或查询失败，检查客户端是否已连接
        if db.client:
            health_status["database"] = "connected (client ready)"
        else:
            health_status["database"] = f"error: {str(e)}"
            health_status["status"] = "unhealthy"
    
    # 检查 Redis 连接
    if redis_client.is_connected():
        try:
            await redis_client.client.ping()
            health_status["redis"] = "connected"
        except Exception as e:
            health_status["redis"] = f"error: {str(e)}"
    else:
        health_status["redis"] = "not_connected"
        # Redis 不可用不影响整体健康状态（有降级策略）
    
    return health_status


# ==================== 注册 API 路由 ====================

from app.routers import config, options, user, records, favorites, templates, scenarios, generate, results, auth

app.include_router(config.router)
app.include_router(options.router)
app.include_router(user.router)
app.include_router(records.router)
app.include_router(favorites.router)
app.include_router(templates.router)
app.include_router(scenarios.router)
app.include_router(generate.router)
app.include_router(results.router)
app.include_router(auth.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

