"""
Supabase JWT 验证模块
验证来自 Supabase 的 JWT token
"""
import jwt
from typing import Optional
from datetime import datetime
import httpx
from app.config import settings
from loguru import logger


class SupabaseAuth:
    """Supabase 认证管理类"""
    
    def __init__(self):
        self.jwt_secret = settings.SUPABASE_JWT_SECRET
        self.supabase_url = settings.SUPABASE_URL
        self._public_key: Optional[str] = None
    
    async def get_public_key(self) -> Optional[str]:
        """从 Supabase 获取 JWT 公钥"""
        if self._public_key:
            return self._public_key
        
        try:
            # Supabase 使用 HS256 算法，直接使用 JWT_SECRET 验证
            # 如果需要获取公钥，可以从 Supabase 的 JWKS 端点获取
            # 但通常 Supabase 使用对称密钥，直接使用 JWT_SECRET 即可
            return self.jwt_secret
        except Exception as e:
            logger.error(f"获取 Supabase 公钥失败: {e}")
            return None
    
    def verify_token(self, token: str) -> Optional[dict]:
        """
        验证 JWT token
        
        Args:
            token: JWT token 字符串
            
        Returns:
            解码后的 token payload，如果验证失败返回 None
        """
        try:
            # 使用 HS256 算法验证 token
            # Supabase 使用对称密钥签名
            payload = jwt.decode(
                token,
                self.jwt_secret,
                algorithms=["HS256"],
                options={
                    "verify_signature": True,
                    "verify_exp": True,
                    "verify_iat": True,
                }
            )
            
            # 验证 token 是否过期
            exp = payload.get("exp")
            if exp and datetime.fromtimestamp(exp) < datetime.utcnow():
                logger.warning("Token 已过期")
                return None
            
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token 已过期")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Token 验证失败: {e}")
            return None
        except Exception as e:
            logger.error(f"Token 验证异常: {e}")
            return None
    
    def get_user_id(self, token: str) -> Optional[str]:
        """
        从 token 中提取用户 ID
        
        Args:
            token: JWT token 字符串
            
        Returns:
            用户 ID (UUID)，如果验证失败返回 None
        """
        payload = self.verify_token(token)
        if not payload:
            return None
        
        # Supabase JWT 中的用户 ID 在 'sub' 字段中
        user_id = payload.get("sub")
        if not user_id:
            logger.warning("Token 中未找到用户 ID")
            return None
        
        return user_id
    
    def extract_token_from_header(self, authorization: Optional[str]) -> Optional[str]:
        """
        从 Authorization header 中提取 token
        
        Args:
            authorization: Authorization header 值，格式为 "Bearer {token}"
            
        Returns:
            token 字符串，如果格式不正确返回 None
        """
        if not authorization:
            return None
        
        try:
            scheme, token = authorization.split(" ", 1)
            if scheme.lower() != "bearer":
                logger.warning(f"不支持的认证方案: {scheme}")
                return None
            return token
        except ValueError:
            logger.warning("Authorization header 格式不正确")
            return None


# 全局认证实例
supabase_auth = SupabaseAuth()

