"""
配置管理模块
读取环境变量，管理应用配置
"""
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """应用配置"""
    
    # 应用基础配置
    APP_NAME: str = "NewWenanGenerationBackend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Supabase 配置
    SUPABASE_URL: str = Field(..., description="Supabase 项目 URL")
    SUPABASE_ANON_KEY: str = Field(..., description="Supabase 匿名密钥")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(..., description="Supabase 服务角色密钥")
    SUPABASE_JWT_SECRET: str = Field(..., description="Supabase JWT 密钥")
    

    # Redis 配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""
    REDIS_DB: int = 0
    REDIS_URL: str = Field(default="", description="Redis 连接 URL（可选，如果提供则优先使用）")
    
    # CORS 配置
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8081"
    
    # 日志级别
    LOG_LEVEL: str = "INFO"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """解析 CORS 源列表"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    @property
    def redis_url(self) -> str:
        """获取 Redis 连接 URL"""
        if self.REDIS_URL:
            return self.REDIS_URL
        
        if self.REDIS_PASSWORD:
            return (
                f"redis://:{self.REDIS_PASSWORD}@"
                f"{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
            )
        else:
            return (
                f"redis://{self.REDIS_HOST}:"
                f"{self.REDIS_PORT}/{self.REDIS_DB}"
            )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        # 允许额外的环境变量（忽略不再使用的数据库配置字段）
        extra = "ignore"


# 全局配置实例
settings = Settings()

