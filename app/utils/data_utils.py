"""
数据转换工具函数
"""
from typing import Any, Dict, List, Optional
from datetime import datetime
import json


def format_uuid(uuid_value: Any) -> str:
    """格式化 UUID 为字符串"""
    if uuid_value is None:
        return ""
    return str(uuid_value)


def format_jsonb(value: Any) -> Optional[Dict | List]:
    """格式化 JSONB 值"""
    if value is None:
        return None
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return value


def format_array(value: Any) -> Optional[List]:
    """格式化 PostgreSQL 数组值"""
    if value is None:
        return None
    if isinstance(value, list):
        return value
    return list(value) if value else []


def safe_get(data: Dict, key: str, default: Any = None) -> Any:
    """安全获取字典值"""
    return data.get(key, default) if data else default

