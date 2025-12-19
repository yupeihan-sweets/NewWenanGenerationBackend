"""
数据库连接模块
使用 asyncpg 进行异步 PostgreSQL 连接
"""
import asyncio
import asyncpg
from typing import Optional
from app.config import settings
from loguru import logger


class Database:
    """数据库连接管理类"""
    
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        """创建数据库连接池"""
        try:
            # 检查是否为 Supabase 连接（需要 SSL）
            is_supabase = "supabase.co" in settings.DATABASE_URL
            
            # 构建连接参数
            pool_kwargs = {
                "min_size": 1,  # 减少最小连接数，避免连接超时
                "max_size": 10,
                "command_timeout": 10,  # 减少命令超时时间
                "server_settings": {
                    "application_name": "NewWenanGenerationBackend"
                }
            }
            
            # Supabase 连接：psql 使用 SSL 连接成功，所以我们也需要使用 SSL
            if is_supabase:
                # 使用 SSL，但不验证证书（Supabase 使用自签名证书）
                import ssl
                ssl_context = ssl.create_default_context()
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE
                pool_kwargs["ssl"] = ssl_context
                logger.info("🔒 检测到 Supabase 连接，启用 SSL（不验证证书）")
            
            # 如果 DATABASE_URL 是完整连接字符串，直接使用
            if settings.DATABASE_URL.startswith("postgresql://") or settings.DATABASE_URL.startswith("postgres://"):
                # 使用 asyncio.wait_for 添加连接超时
                self.pool = await asyncio.wait_for(
                    asyncpg.create_pool(
                        settings.DATABASE_URL,
                        **pool_kwargs
                    ),
                    timeout=10.0  # 10秒连接超时
                )
            else:
                # 如果不是完整 URL，尝试解析（通常不会到这里）
                self.pool = await asyncio.wait_for(
                    asyncpg.create_pool(
                        settings.DATABASE_URL,
                        **pool_kwargs
                    ),
                    timeout=10.0
                )
            
            logger.info("✅ 数据库连接池创建成功")
        except asyncio.TimeoutError:
            logger.error("❌ 数据库连接超时（超过10秒）")
            logger.error("💡 可能的原因：")
            logger.error("   1. Supabase 项目可能已暂停（免费版会暂停）")
            logger.error("   2. 网络连接问题")
            logger.error("   3. 防火墙阻止了连接")
            raise
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ 数据库连接失败: {error_msg}")
            if "password" in error_msg.lower() or "authentication" in error_msg.lower():
                logger.error("💡 可能是密码错误，请检查 DATABASE_URL 中的密码")
            elif "timeout" in error_msg.lower():
                logger.error("💡 连接超时，请检查网络连接")
            else:
                logger.error("💡 请检查 DATABASE_URL 配置是否正确")
            raise
    
    async def disconnect(self):
        """关闭数据库连接池"""
        if self.pool:
            await self.pool.close()
            logger.info("✅ 数据库连接池已关闭")
    
    async def execute(self, query: str, *args):
        """执行 SQL 查询（无返回结果）"""
        async with self.pool.acquire() as connection:
            return await connection.execute(query, *args)
    
    async def fetch(self, query: str, *args):
        """执行 SQL 查询（返回多行）"""
        async with self.pool.acquire() as connection:
            return await connection.fetch(query, *args)
    
    async def fetchrow(self, query: str, *args):
        """执行 SQL 查询（返回单行）"""
        async with self.pool.acquire() as connection:
            return await connection.fetchrow(query, *args)
    
    async def fetchval(self, query: str, *args):
        """执行 SQL 查询（返回单个值）"""
        async with self.pool.acquire() as connection:
            return await connection.fetchval(query, *args)
    
    def get_pool(self) -> asyncpg.Pool:
        """获取连接池实例"""
        if not self.pool:
            raise RuntimeError("数据库连接池未初始化，请先调用 connect()")
        return self.pool


# 全局数据库实例
db = Database()

