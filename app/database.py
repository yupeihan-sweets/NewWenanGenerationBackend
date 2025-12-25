"""
数据库连接模块
使用 Supabase Python 客户端库（通过 HTTP REST API）
避免 Windows DNS 解析问题
"""
import re
from typing import Optional, List, Dict, Any
from supabase import create_client, Client
from app.config import settings
from loguru import logger


class Database:
    """数据库连接管理类（使用 Supabase 客户端）"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self._connected = False
    
    async def connect(self):
        """创建 Supabase 客户端连接"""
        try:
            # 使用 Supabase URL 和 Service Role Key
            # Service Role Key 有完整权限，可以绕过 RLS（Row Level Security）
            if not settings.SUPABASE_URL:
                raise ValueError("SUPABASE_URL 未配置")
            if not settings.SUPABASE_SERVICE_ROLE_KEY:
                raise ValueError("SUPABASE_SERVICE_ROLE_KEY 未配置")
            
            # 创建 Supabase 客户端（同步客户端，但我们在异步环境中使用）
            self.client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_SERVICE_ROLE_KEY
            )
            
            # 测试连接
            try:
                # 尝试查询一个简单的表来验证连接
                response = self.client.table("users").select("id").limit(1).execute()
                self._connected = True
                logger.info("✅ Supabase 客户端连接成功（通过 HTTP REST API）")
                logger.info(f"   URL: {settings.SUPABASE_URL}")
                logger.info("   💡 使用 Supabase REST API，无需直接连接数据库，避免 DNS 解析问题")
            except Exception as e:
                # 如果 users 表不存在，尝试其他方式验证
                logger.warning(f"⚠️  连接测试失败（可能表不存在）: {e}")
                logger.info("✅ Supabase 客户端已创建（连接将在首次查询时验证）")
                self._connected = True
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"❌ Supabase 客户端创建失败: {error_msg}")
            logger.error("💡 请检查:")
            logger.error("   1. SUPABASE_URL 是否正确")
            logger.error("   2. SUPABASE_SERVICE_ROLE_KEY 是否正确")
            logger.error("   3. 网络连接是否正常")
            raise
    
    async def disconnect(self):
        """关闭数据库连接"""
        if self.client:
            # Supabase 客户端不需要显式关闭
            self._connected = False
            logger.info("✅ Supabase 客户端已断开")
    
    def _parse_select_query(self, query: str, *args) -> Optional[Dict[str, Any]]:
        """
        解析 SELECT 查询，转换为 Supabase 查询参数
        返回: {
            'table': table_name,
            'select': fields,
            'filters': filters_dict,
            'order': order_by_field,
            'order_desc': bool,
            'limit': limit,
            'offset': offset
        }
        """
        # 移除多余空白和换行
        query = re.sub(r'\s+', ' ', query.strip())
        
        # 提取表名
        table_match = re.search(r'FROM\s+(\w+)', query, re.IGNORECASE)
        if not table_match:
            return None
        table_name = table_match.group(1)
        
        # 提取字段
        select_match = re.search(r'SELECT\s+(.+?)\s+FROM', query, re.IGNORECASE)
        if select_match:
            fields_str = select_match.group(1).strip()
            if fields_str == '*':
                select_fields = '*'
            else:
                # 提取字段列表，处理别名
                # PostgREST 使用 field:alias 格式，而不是 field AS alias
                fields = []
                for field in fields_str.split(','):
                    field = field.strip()
                    # 处理别名 AS -> 转换为 PostgREST 格式 field:alias
                    if ' AS ' in field.upper():
                        parts = re.split(r'\s+AS\s+', field, flags=re.IGNORECASE)
                        original_field = parts[0].strip()
                        alias = parts[1].strip() if len(parts) > 1 else None
                        if alias:
                            # PostgREST 格式：field:alias
                            fields.append(f"{original_field}:{alias}")
                        else:
                            fields.append(original_field)
                    else:
                        fields.append(field)
                select_fields = ','.join(fields)
        else:
            select_fields = '*'
        
        # 提取 WHERE 条件
        where_match = re.search(r'WHERE\s+(.+?)(?:\s+ORDER\s+BY|\s+LIMIT|\s+OFFSET|$)', query, re.IGNORECASE)
        filters = {}
        if where_match:
            where_clause = where_match.group(1).strip()
            # 解析简单的等值查询：field = $1
            # 匹配模式：字段名 = $数字
            param_pattern = r'(\w+)\s*=\s*\$(\d+)'
            matches = re.finditer(param_pattern, where_clause)
            for match in matches:
                field_name = match.group(1)
                param_index = int(match.group(2)) - 1
                if param_index < len(args):
                    filters[field_name] = args[param_index]
        
        # 提取 ORDER BY
        order_match = re.search(r'ORDER\s+BY\s+(.+?)(?:\s+LIMIT|\s+OFFSET|$)', query, re.IGNORECASE)
        order_by = None
        order_desc = False
        if order_match:
            order_clause = order_match.group(1).strip()
            # 提取字段和方向
            # 移除可能的 ASC/DESC 关键字，只保留字段名
            field = re.sub(r'\s+(ASC|DESC).*$', '', order_clause, flags=re.IGNORECASE).strip()
            # 检查是否有 DESC
            if 'DESC' in order_clause.upper():
                order_desc = True
            # Supabase order 方法需要字段名和 desc 参数分开
            order_by = field
        
        # 提取 LIMIT 和 OFFSET
        limit_match = re.search(r'LIMIT\s+(\d+)', query, re.IGNORECASE)
        limit = None
        if limit_match:
            limit = int(limit_match.group(1))
        else:
            # 检查参数中的 LIMIT
            limit_pattern = r'LIMIT\s+\$(\d+)'
            limit_param_match = re.search(limit_pattern, query, re.IGNORECASE)
            if limit_param_match:
                param_index = int(limit_param_match.group(1)) - 1
                if param_index < len(args):
                    limit = args[param_index]
        
        offset_match = re.search(r'OFFSET\s+(\d+)', query, re.IGNORECASE)
        offset = None
        if offset_match:
            offset = int(offset_match.group(1))
        else:
            # 检查参数中的 OFFSET
            offset_pattern = r'OFFSET\s+\$(\d+)'
            offset_param_match = re.search(offset_pattern, query, re.IGNORECASE)
            if offset_param_match:
                param_index = int(offset_param_match.group(1)) - 1
                if param_index < len(args):
                    offset = args[param_index]
        
        return {
            'table': table_name,
            'select': select_fields,
            'filters': filters,
            'order': order_by,
            'order_desc': order_desc,
            'limit': limit,
            'offset': offset
        }
    
    async def execute(self, query: str, *args):
        """执行 SQL 查询（无返回结果）"""
        if not self.client:
            raise RuntimeError("数据库未连接，请先调用 connect()")
        
        query_upper = query.strip().upper()
        
        if query_upper.startswith('INSERT'):
            # INSERT 语句 - 需要解析字段和值
            table_match = re.search(r'INTO\s+(\w+)', query, re.IGNORECASE)
            if table_match:
                table_name = table_match.group(1)
                # 提取字段列表
                columns_match = re.search(r'\((.+?)\)', query)
                if columns_match:
                    columns = [c.strip() for c in columns_match.group(1).split(',')]
                    # 提取 VALUES
                    values_match = re.search(r'VALUES\s*\((.+?)\)', query, re.IGNORECASE)
                    if values_match:
                        # 解析值（简化处理，假设都是参数）
                        values_str = values_match.group(1)
                        param_pattern = r'\$(\d+)'
                        param_matches = re.findall(param_pattern, values_str)
                        values = {}
                        for i, col in enumerate(columns):
                            if i < len(args):
                                values[col] = args[i]
                        
                        response = self.client.table(table_name).insert(values).execute()
                        return response
                logger.warning(f"⚠️  无法解析 INSERT 查询: {query[:100]}")
        
        elif query_upper.startswith('UPDATE'):
            # UPDATE 语句
            table_match = re.search(r'UPDATE\s+(\w+)', query, re.IGNORECASE)
            if table_match:
                table_name = table_match.group(1)
                # 提取 SET 子句
                set_match = re.search(r'SET\s+(.+?)(?:\s+WHERE|$)', query, re.IGNORECASE)
                if set_match:
                    set_clause = set_match.group(1)
                    # 解析 field = $1 模式
                    updates = {}
                    param_pattern = r'(\w+)\s*=\s*\$(\d+)'
                    matches = re.finditer(param_pattern, set_clause)
                    for match in matches:
                        field = match.group(1)
                        param_index = int(match.group(2)) - 1
                        if param_index < len(args):
                            updates[field] = args[param_index]
                    
                    # 提取 WHERE 条件
                    where_match = re.search(r'WHERE\s+(.+?)$', query, re.IGNORECASE)
                    if where_match:
                        where_clause = where_match.group(1)
                        # 解析 WHERE field = $N
                        where_param_pattern = r'(\w+)\s*=\s*\$(\d+)'
                        where_matches = list(re.finditer(where_param_pattern, where_clause))
                        if where_matches:
                            match = where_matches[0]
                            filter_field = match.group(1)
                            param_index = int(match.group(2)) - 1
                            if param_index < len(args):
                                response = self.client.table(table_name).update(updates).eq(filter_field, args[param_index]).execute()
                                return response
                logger.warning(f"⚠️  无法解析 UPDATE 查询: {query[:100]}")
        
        elif query_upper.startswith('DELETE'):
            # DELETE 语句
            table_match = re.search(r'FROM\s+(\w+)', query, re.IGNORECASE)
            if table_match:
                table_name = table_match.group(1)
                # 提取 WHERE 条件
                where_match = re.search(r'WHERE\s+(.+?)$', query, re.IGNORECASE)
                if where_match:
                    where_clause = where_match.group(1)
                    # 解析 WHERE field = $N
                    where_param_pattern = r'(\w+)\s*=\s*\$(\d+)'
                    where_matches = list(re.finditer(where_param_pattern, where_clause))
                    if where_matches:
                        match = where_matches[0]
                        filter_field = match.group(1)
                        param_index = int(match.group(2)) - 1
                        if param_index < len(args):
                            response = self.client.table(table_name).delete().eq(filter_field, args[param_index]).execute()
                            return response
                logger.warning(f"⚠️  无法解析 DELETE 查询: {query[:100]}")
        
        # 如果无法解析，记录警告
        logger.warning(f"⚠️  无法执行的查询类型: {query[:200]}")
        logger.warning("💡 请考虑将查询转换为 Supabase 查询语法")
        return None
    
    async def fetch(self, query: str, *args) -> List[Dict[str, Any]]:
        """执行 SQL 查询（返回多行）"""
        if not self.client:
            raise RuntimeError("数据库未连接，请先调用 connect()")
        
        query_upper = query.strip().upper()
        
        if query_upper.startswith('SELECT'):
            # 处理简单的 SELECT 1 类型查询（没有 FROM 子句）
            if 'FROM' not in query_upper:
                # 对于 SELECT 1 这样的查询，直接返回结果
                # 尝试提取 SELECT 的值
                select_match = re.search(r'SELECT\s+(.+?)(?:\s+WHERE|\s+ORDER|\s+LIMIT|$)', query, re.IGNORECASE)
                if select_match:
                    value_str = select_match.group(1).strip()
                    # 如果是数字，返回数字
                    try:
                        value = int(value_str)
                        return [{"?column?": value}]
                    except ValueError:
                        # 如果不是数字，返回字符串
                        return [{"?column?": value_str}]
                return [{"?column?": 1}]
            
            # 检查是否是全文搜索查询（模板搜索）
            if '@@' in query or 'ts_rank' in query.lower() or 'plainto_tsquery' in query.lower():
                # 尝试使用 RPC 函数
                if 'templates' in query.lower() and 'search_vector' in query.lower():
                    # 提取参数
                    keyword = None
                    limit_val = 20
                    offset_val = 0
                    
                    # 从参数中提取
                    if args and len(args) > 0:
                        keyword = args[0]
                    if args and len(args) > 1:
                        limit_val = args[1]
                    if args and len(args) > 2:
                        offset_val = args[2]
                    
                    if keyword:
                        try:
                            # 调用 RPC 函数
                            response = self.client.rpc('search_templates', {
                                'keyword': keyword,
                                'result_limit': limit_val,
                                'result_offset': offset_val
                            }).execute()
                            
                            if response.data:
                                return response.data
                            return []
                        except Exception as e:
                            logger.error(f"❌ RPC 调用失败: {e}")
                            logger.error("💡 请确保已创建 search_templates 函数（运行 schema_supabase_functions.sql）")
                            raise
                    else:
                        logger.warning("⚠️  全文搜索查询缺少关键字参数")
                        return []
                
                logger.warning(f"⚠️  全文搜索查询需要特殊处理: {query[:100]}")
                logger.warning("💡 建议：创建数据库函数（RPC）来处理全文搜索")
                return []
            
            # 尝试解析为 Supabase 查询
            parsed = self._parse_select_query(query, *args)
            if parsed:
                table_name = parsed['table']
                select_fields = parsed['select']
                filters = parsed['filters']
                order_by = parsed['order']
                order_desc = parsed.get('order_desc', False)
                limit = parsed['limit']
                offset = parsed['offset']
                
                try:
                    # 构建 Supabase 查询
                    query_builder = self.client.table(table_name).select(select_fields)
                    
                    # 应用 WHERE 条件
                    for field, value in filters.items():
                        query_builder = query_builder.eq(field, value)
                    
                    # 应用 ORDER BY
                    # PostgREST 的 order 方法：order(column: str, desc: bool = False)
                    if order_by:
                        query_builder = query_builder.order(order_by, desc=order_desc)
                    
                    # 应用 LIMIT
                    if limit:
                        query_builder = query_builder.limit(limit)
                    
                    # 应用 OFFSET
                    if offset:
                        query_builder = query_builder.offset(offset)
                    
                    # 执行查询
                    response = query_builder.execute()
                    
                    # 转换为字典列表
                    if response.data:
                        return response.data
                    return []
                    
                except Exception as e:
                    logger.error(f"❌ Supabase 查询失败: {e}")
                    logger.error(f"   查询: {query[:200]}")
                    raise
        
        # 非 SELECT 查询
        logger.warning(f"⚠️  fetch() 方法不支持非 SELECT 查询: {query[:100]}")
        return []
    
    async def fetchrow(self, query: str, *args) -> Optional[Dict[str, Any]]:
        """执行 SQL 查询（返回单行）"""
        results = await self.fetch(query, *args)
        return results[0] if results else None
    
    async def fetchval(self, query: str, *args) -> Any:
        """执行 SQL 查询（返回单个值）"""
        row = await self.fetchrow(query, *args)
        if row:
            # 返回第一列的值
            return list(row.values())[0] if row else None
        return None
    
    def get_pool(self):
        """获取客户端实例（兼容性方法）"""
        if not self.client:
            raise RuntimeError("数据库连接未初始化，请先调用 connect()")
        return self.client


# 全局数据库实例
db = Database()
