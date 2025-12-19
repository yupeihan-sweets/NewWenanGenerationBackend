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
    
    # 检查数据库连接
    try:
        result = await db.fetchval("SELECT 1")
        if result == 1:
            health_status["database"] = "connected"
        else:
            health_status["database"] = "error"
    except Exception as e:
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


@app.get("/test/database")
async def test_database():
    """测试数据库连接"""
    try:
        # 测试基本查询
        result = await db.fetchval("SELECT 1")
        
        # 测试查询用户表结构
        tables = await db.fetch("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        return {
            "success": True,
            "message": "数据库连接成功",
            "test_query": result,
            "tables": [row["table_name"] for row in tables]
        }
    except Exception as e:
        logger.error(f"数据库测试失败: {e}")
        return {
            "success": False,
            "message": f"数据库连接失败: {str(e)}"
        }


@app.get("/test/redis")
async def test_redis():
    """测试 Redis 连接"""
    if not redis_client.is_connected():
        return {
            "success": False,
            "message": "Redis 未连接"
        }
    
    try:
        # 测试基本操作
        test_key = "test:connection"
        test_value = "test_value"
        
        # SET
        await redis_client.set(test_key, test_value, ex=10)
        
        # GET
        value = await redis_client.get(test_key)
        
        # DELETE
        await redis_client.delete(test_key)
        
        return {
            "success": True,
            "message": "Redis 连接成功",
            "test": {
                "set": "ok",
                "get": value,
                "delete": "ok"
            }
        }
    except Exception as e:
        logger.error(f"Redis 测试失败: {e}")
        return {
            "success": False,
            "message": f"Redis 测试失败: {str(e)}"
        }


@app.get("/test/config")
async def test_config():
    """测试配置加载"""
    return {
        "success": True,
        "config": {
            "app_name": settings.APP_NAME,
            "app_version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "debug": settings.DEBUG,
            "supabase_url": settings.SUPABASE_URL[:30] + "..." if len(settings.SUPABASE_URL) > 30 else settings.SUPABASE_URL,
            "database_connected": "supabase.co" in settings.DATABASE_URL if settings.DATABASE_URL else False,
            "redis_host": settings.REDIS_HOST,
            "redis_port": settings.REDIS_PORT,
        }
    }


@app.get("/test/auth")
async def test_auth():
    """测试 JWT 验证配置"""
    from app.auth import supabase_auth
    
    return {
        "success": True,
        "message": "JWT 验证配置已加载",
        "config": {
            "supabase_url": settings.SUPABASE_URL[:30] + "..." if len(settings.SUPABASE_URL) > 30 else settings.SUPABASE_URL,
            "jwt_secret_configured": bool(settings.SUPABASE_JWT_SECRET and settings.SUPABASE_JWT_SECRET != "your-jwt-secret"),
            "jwt_secret_length": len(settings.SUPABASE_JWT_SECRET) if settings.SUPABASE_JWT_SECRET else 0
        }
    }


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

