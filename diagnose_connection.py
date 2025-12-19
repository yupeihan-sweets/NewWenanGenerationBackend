"""
数据库连接诊断工具
帮助诊断 Supabase 数据库连接问题
"""
import asyncio
import sys
from urllib.parse import urlparse
from loguru import logger

logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>",
    level="INFO"
)


async def diagnose():
    """诊断数据库连接问题"""
    from app.config import settings
    
    logger.info("=" * 60)
    logger.info("数据库连接诊断工具")
    logger.info("=" * 60)
    
    # 1. 检查 DATABASE_URL 格式
    logger.info("\n📋 检查 DATABASE_URL 配置...")
    try:
        db_url = settings.DATABASE_URL
        parsed = urlparse(db_url)
        
        logger.info(f"  ✅ 连接字符串格式正确")
        logger.info(f"  - 协议: {parsed.scheme}")
        logger.info(f"  - 主机: {parsed.hostname}")
        logger.info(f"  - 端口: {parsed.port}")
        logger.info(f"  - 数据库: {parsed.path}")
        logger.info(f"  - 用户名: {parsed.username}")
        logger.info(f"  - 密码: {'已设置' if parsed.password else '未设置'}")
        
        if not parsed.password:
            logger.error("  ❌ 密码未设置！")
            return
        
        if "supabase.co" not in parsed.hostname:
            logger.warning("  ⚠️  主机名不包含 'supabase.co'，可能不是 Supabase 连接")
    except Exception as e:
        logger.error(f"  ❌ DATABASE_URL 格式错误: {e}")
        return
    
    # 2. 测试网络连接
    logger.info("\n🌐 测试网络连接...")
    try:
        import socket
        hostname = parsed.hostname
        port = parsed.port or 5432
        
        logger.info(f"  🔄 正在连接 {hostname}:{port}...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((hostname, port))
        sock.close()
        
        if result == 0:
            logger.info(f"  ✅ 网络连接正常（端口 {port} 可访问）")
        else:
            logger.error(f"  ❌ 无法连接到 {hostname}:{port}")
            logger.error("  💡 可能的原因：")
            logger.error("     - 网络防火墙阻止了连接")
            logger.error("     - Supabase 项目已暂停")
            logger.error("     - 主机名或端口错误")
            return
    except Exception as e:
        logger.error(f"  ❌ 网络测试失败: {e}")
        return
    
    # 3. 测试数据库连接（不使用 SSL）
    logger.info("\n🗄️  测试数据库连接（不使用 SSL）...")
    try:
        import asyncpg
        
        # 构建不使用 SSL 的连接字符串
        test_url = db_url.replace("postgresql://", "postgresql://").replace("postgres://", "postgresql://")
        
        logger.info("  🔄 尝试连接（5秒超时）...")
        conn = await asyncio.wait_for(
            asyncpg.connect(
                test_url,
                ssl=False,  # 明确不使用 SSL
                timeout=5
            ),
            timeout=5.0
        )
        
        # 测试查询
        result = await conn.fetchval("SELECT 1")
        await conn.close()
        
        if result == 1:
            logger.info("  ✅ 数据库连接成功（不使用 SSL）")
            logger.info("  💡 建议：在 Supabase Dashboard 中开启 'Enforce SSL' 以提高安全性")
        else:
            logger.error("  ❌ 连接成功但查询失败")
    except asyncio.TimeoutError:
        logger.error("  ❌ 连接超时")
        logger.error("  💡 可能的原因：")
        logger.error("     - Supabase 项目已暂停（免费版会暂停）")
        logger.error("     - 数据库密码错误")
        logger.error("     - 网络延迟过高")
    except Exception as e:
        error_msg = str(e)
        logger.error(f"  ❌ 连接失败: {error_msg}")
        
        if "password" in error_msg.lower() or "authentication" in error_msg.lower():
            logger.error("  💡 可能是密码错误，请检查 DATABASE_URL 中的密码")
        elif "timeout" in error_msg.lower():
            logger.error("  💡 连接超时，可能是网络问题或项目已暂停")
        else:
            logger.error("  💡 请检查连接配置")
    
    # 4. 测试数据库连接（使用 SSL）
    logger.info("\n🔒 测试数据库连接（使用 SSL）...")
    try:
        import asyncpg
        
        logger.info("  🔄 尝试 SSL 连接（5秒超时）...")
        conn = await asyncio.wait_for(
            asyncpg.connect(
                db_url,
                ssl="require",  # 要求 SSL
                timeout=5
            ),
            timeout=5.0
        )
        
        result = await conn.fetchval("SELECT 1")
        await conn.close()
        
        if result == 1:
            logger.info("  ✅ 数据库连接成功（使用 SSL）")
    except Exception as e:
        error_msg = str(e)
        if "ssl" in error_msg.lower():
            logger.warning(f"  ⚠️  SSL 连接失败: {error_msg}")
            logger.info("  💡 这是正常的，因为 Supabase 的 'Enforce SSL' 已关闭")
        else:
            logger.error(f"  ❌ SSL 连接失败: {error_msg}")
    
    logger.info("\n" + "=" * 60)
    logger.info("诊断完成")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(diagnose())
    except KeyboardInterrupt:
        logger.info("\n诊断已取消")
    except Exception as e:
        logger.error(f"\n诊断异常: {e}")
        import traceback
        traceback.print_exc()

