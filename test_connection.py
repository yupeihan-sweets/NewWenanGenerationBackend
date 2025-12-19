"""
快速测试脚本
用于测试 Supabase 配置和连接
"""
import asyncio
import sys
from loguru import logger

# 配置日志
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
    level="INFO"
)


async def test_all():
    """测试所有连接"""
    from app.config import settings
    from app.database import db
    from app.redis_client import redis_client
    from app.auth import supabase_auth
    
    logger.info("=" * 60)
    logger.info("开始测试 Supabase 配置和连接")
    logger.info("=" * 60)
    
    # 1. 测试配置加载
    logger.info("\n📋 测试配置加载...")
    try:
        logger.info(f"  ✅ APP_NAME: {settings.APP_NAME}")
        logger.info(f"  ✅ SUPABASE_URL: {settings.SUPABASE_URL[:50]}...")
        logger.info(f"  ✅ DATABASE_URL: {'已配置' if settings.DATABASE_URL else '未配置'}")
        logger.info(f"  ✅ JWT_SECRET: {'已配置' if settings.SUPABASE_JWT_SECRET and settings.SUPABASE_JWT_SECRET != 'your-jwt-secret' else '⚠️  未配置或使用默认值'}")
        logger.info(f"  ✅ REDIS_HOST: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
    except Exception as e:
        logger.error(f"  ❌ 配置加载失败: {e}")
        return False
    
    # 2. 测试数据库连接
    logger.info("\n🗄️  测试数据库连接...")
    try:
        logger.info("  🔄 正在连接数据库（可能需要几秒钟）...")
        await db.connect()
        logger.info("  ✅ 数据库连接成功")
        
        result = await db.fetchval("SELECT 1")
        if result == 1:
            logger.info("  ✅ 数据库查询测试成功")
            
            # 查询表列表
            try:
                tables = await db.fetch("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                    ORDER BY table_name
                """)
                logger.info(f"  ✅ 找到 {len(tables)} 个表: {', '.join([t['table_name'] for t in tables[:5]])}")
            except Exception as e:
                logger.warning(f"  ⚠️  查询表列表失败: {e}")
        else:
            logger.error("  ❌ 数据库查询失败")
            return False
    except asyncio.TimeoutError:
        logger.error("  ❌ 数据库连接超时")
        logger.error("  💡 请检查:")
        logger.error("     - 网络连接是否正常")
        logger.error("     - Supabase 项目是否正常运行")
        logger.error("     - 防火墙是否阻止了连接")
        return False
    except Exception as e:
        error_msg = str(e)
        logger.error(f"  ❌ 数据库连接失败: {error_msg}")
        logger.error("  💡 请检查:")
        logger.error("     - DATABASE_URL 是否正确（格式: postgresql://postgres:password@db.xxx.supabase.co:5432/postgres）")
        logger.error("     - 数据库密码是否正确")
        logger.error("     - 网络连接是否正常")
        if "password" in error_msg.lower() or "authentication" in error_msg.lower():
            logger.error("     - ⚠️  可能是密码错误，请检查 .env 文件中的 DATABASE_URL")
        return False
    finally:
        try:
            await db.disconnect()
        except:
            pass
    
    # 3. 测试 Redis 连接
    logger.info("\n🔴 测试 Redis 连接...")
    try:
        await redis_client.connect()
        if redis_client.is_connected():
            await redis_client.client.ping()
            logger.info("  ✅ Redis 连接成功")
            
            # 测试基本操作
            await redis_client.set("test:connection", "ok", ex=5)
            value = await redis_client.get("test:connection")
            if value == "ok":
                logger.info("  ✅ Redis 读写测试成功")
        else:
            logger.warning("  ⚠️  Redis 未连接（将降级到数据库查询）")
    except Exception as e:
        logger.warning(f"  ⚠️  Redis 连接失败: {e}")
        logger.warning("  💡 Redis 不可用不影响应用运行（有降级策略）")
    finally:
        await redis_client.disconnect()
    
    # 4. 测试 JWT 验证配置
    logger.info("\n🔐 测试 JWT 验证配置...")
    try:
        if settings.SUPABASE_JWT_SECRET and settings.SUPABASE_JWT_SECRET != "your-jwt-secret":
            logger.info("  ✅ JWT_SECRET 已配置")
            logger.info(f"  ✅ JWT_SECRET 长度: {len(settings.SUPABASE_JWT_SECRET)}")
        else:
            logger.warning("  ⚠️  JWT_SECRET 未配置或使用默认值")
            logger.warning("  💡 请在 .env 文件中配置正确的 SUPABASE_JWT_SECRET")
    except Exception as e:
        logger.error(f"  ❌ JWT 配置检查失败: {e}")
    
    logger.info("\n" + "=" * 60)
    logger.info("测试完成！")
    logger.info("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        asyncio.run(test_all())
    except KeyboardInterrupt:
        logger.info("\n测试已取消")
    except Exception as e:
        logger.error(f"\n测试异常: {e}")
        sys.exit(1)

