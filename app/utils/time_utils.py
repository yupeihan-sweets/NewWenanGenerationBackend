"""
时间工具函数
处理时间格式化和相对时间显示
"""
from datetime import datetime, timedelta
from typing import Optional


def format_relative_time(dt: datetime) -> str:
    """
    格式化相对时间
    
    Args:
        dt: 目标时间
        
    Returns:
        相对时间字符串，如 "2分钟前"、"昨天 14:30"、"2024-01-01"
    """
    now = datetime.utcnow()
    diff = now - dt
    
    # 如果时间在未来，返回格式化日期
    if diff.total_seconds() < 0:
        return dt.strftime("%Y-%m-%d")
    
    # 小于1分钟
    if diff.total_seconds() < 60:
        seconds = int(diff.total_seconds())
        return f"{seconds}秒前" if seconds > 0 else "刚刚"
    
    # 小于1小时
    if diff.total_seconds() < 3600:
        minutes = int(diff.total_seconds() / 60)
        return f"{minutes}分钟前"
    
    # 小于24小时
    if diff.total_seconds() < 86400:
        hours = int(diff.total_seconds() / 3600)
        return f"{hours}小时前"
    
    # 昨天
    if diff.days == 1:
        return f"昨天 {dt.strftime('%H:%M')}"
    
    # 2-6天前
    if 2 <= diff.days <= 6:
        return f"{diff.days}天前"
    
    # 超过一周，返回格式化日期
    return dt.strftime("%Y-%m-%d")


def format_datetime(dt: Optional[datetime]) -> Optional[str]:
    """
    格式化日期时间为字符串
    
    Args:
        dt: 日期时间对象
        
    Returns:
        格式化后的字符串，格式为 "YYYY-MM-DD HH:MM:SS"
    """
    if dt is None:
        return None
    return dt.strftime("%Y-%m-%d %H:%M:%S")

