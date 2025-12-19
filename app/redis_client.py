"""
Redis 客户端模块
提供 Redis 连接和基础操作，支持错误处理和降级策略
"""
import json
from typing import Optional, Any, Dict, List
import redis.asyncio as aioredis
from app.config import settings
from loguru import logger


class RedisClient:
    """Redis 客户端管理类"""
    
    def __init__(self):
        self.client: Optional[aioredis.Redis] = None
        self._is_connected = False
    
    async def connect(self):
        """连接 Redis"""
        try:
            # 检查是否为 Upstash Redis（需要 SSL）
            is_upstash = "upstash.io" in settings.redis_url
            
            # 对于 Upstash，需要将 redis:// 改为 rediss://（SSL 协议）
            redis_url = settings.redis_url
            if is_upstash and redis_url.startswith("redis://"):
                redis_url = redis_url.replace("redis://", "rediss://", 1)
                logger.info("🔒 检测到 Upstash Redis，使用 rediss:// 协议（SSL）")
            
            # 构建连接参数
            connection_kwargs = {
                "encoding": "utf-8",
                "decode_responses": True,
                "socket_connect_timeout": 10,
                "socket_timeout": 10,
                "retry_on_timeout": True,
                "health_check_interval": 30
            }
            
            # 对于 Upstash，需要配置 SSL 证书验证
            # redis.asyncio 的 from_url 使用 rediss:// 协议时自动启用 SSL
            # 但需要配置证书验证参数
            if is_upstash:
                import ssl
                connection_kwargs["ssl_cert_reqs"] = ssl.CERT_NONE
                connection_kwargs["ssl_check_hostname"] = False
            
            self.client = aioredis.from_url(
                redis_url,
                **connection_kwargs
            )
            
            # 测试连接
            await self.client.ping()
            self._is_connected = True
            logger.info("✅ Redis 连接成功")
        except Exception as e:
            logger.error(f"❌ Redis 连接失败: {e}")
            self._is_connected = False
            # 不抛出异常，允许降级到数据库查询
            logger.warning("⚠️ Redis 不可用，将降级到数据库查询")
    
    async def disconnect(self):
        """断开 Redis 连接"""
        if self.client:
            await self.client.close()
            self._is_connected = False
            logger.info("✅ Redis 连接已关闭")
    
    def is_connected(self) -> bool:
        """检查 Redis 是否已连接"""
        return self._is_connected
    
    async def get(self, key: str) -> Optional[str]:
        """获取字符串值"""
        if not self._is_connected or not self.client:
            return None
        
        try:
            return await self.client.get(key)
        except Exception as e:
            logger.warning(f"Redis GET 操作失败 ({key}): {e}")
            return None
    
    async def set(self, key: str, value: str, ex: Optional[int] = None):
        """设置字符串值"""
        if not self._is_connected or not self.client:
            return False
        
        try:
            await self.client.set(key, value, ex=ex)
            return True
        except Exception as e:
            logger.warning(f"Redis SET 操作失败 ({key}): {e}")
            return False
    
    async def get_json(self, key: str) -> Optional[Any]:
        """获取 JSON 值"""
        value = await self.get(key)
        if value is None:
            return None
        
        try:
            return json.loads(value)
        except json.JSONDecodeError as e:
            logger.warning(f"Redis JSON 解析失败 ({key}): {e}")
            return None
    
    async def set_json(self, key: str, value: Any, ex: Optional[int] = None):
        """设置 JSON 值"""
        try:
            json_str = json.dumps(value, ensure_ascii=False)
            return await self.set(key, json_str, ex=ex)
        except Exception as e:
            logger.warning(f"Redis JSON 序列化失败 ({key}): {e}")
            return False
    
    async def delete(self, *keys: str) -> int:
        """删除键"""
        if not self._is_connected or not self.client:
            return 0
        
        try:
            return await self.client.delete(*keys)
        except Exception as e:
            logger.warning(f"Redis DELETE 操作失败: {e}")
            return 0
    
    async def exists(self, key: str) -> bool:
        """检查键是否存在"""
        if not self._is_connected or not self.client:
            return False
        
        try:
            return bool(await self.client.exists(key))
        except Exception as e:
            logger.warning(f"Redis EXISTS 操作失败 ({key}): {e}")
            return False
    
    async def expire(self, key: str, time: int):
        """设置键的过期时间"""
        if not self._is_connected or not self.client:
            return False
        
        try:
            return await self.client.expire(key, time)
        except Exception as e:
            logger.warning(f"Redis EXPIRE 操作失败 ({key}): {e}")
            return False
    
    async def hgetall(self, key: str) -> Dict[str, str]:
        """获取 Hash 的所有字段和值"""
        if not self._is_connected or not self.client:
            return {}
        
        try:
            return await self.client.hgetall(key)
        except Exception as e:
            logger.warning(f"Redis HGETALL 操作失败 ({key}): {e}")
            return {}
    
    async def hset(self, key: str, mapping: Dict[str, str]):
        """设置 Hash 的字段和值"""
        if not self._is_connected or not self.client:
            return False
        
        try:
            return await self.client.hset(key, mapping=mapping)
        except Exception as e:
            logger.warning(f"Redis HSET 操作失败 ({key}): {e}")
            return False
    
    async def hincrby(self, key: str, field: str, increment: int = 1) -> int:
        """增加 Hash 字段的整数值"""
        if not self._is_connected or not self.client:
            return 0
        
        try:
            return await self.client.hincrby(key, field, increment)
        except Exception as e:
            logger.warning(f"Redis HINCRBY 操作失败 ({key}.{field}): {e}")
            return 0


# 全局 Redis 实例
redis_client = RedisClient()

