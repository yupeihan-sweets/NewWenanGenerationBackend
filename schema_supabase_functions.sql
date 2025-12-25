-- Supabase 数据库函数（RPC）
-- 用于支持通过 Supabase REST API 无法直接执行的复杂查询

-- 1. 全文搜索函数
-- 用于模板搜索功能
CREATE OR REPLACE FUNCTION search_templates(
    keyword TEXT,
    result_limit INTEGER DEFAULT 20,
    result_offset INTEGER DEFAULT 0
)
RETURNS TABLE (
    id UUID,
    title VARCHAR,
    icon VARCHAR,
    category VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        t.id,
        t.title,
        t.icon,
        t.category
    FROM templates t
    WHERE t.search_vector @@ plainto_tsquery('simple', keyword)
    ORDER BY ts_rank(t.search_vector, plainto_tsquery('simple', keyword)) DESC
    LIMIT result_limit
    OFFSET result_offset;
END;
$$ LANGUAGE plpgsql;

-- 2. 用户统计函数（如果需要复杂聚合）
CREATE OR REPLACE FUNCTION get_user_stats(user_id_param UUID)
RETURNS TABLE (
    generate_count INTEGER,
    favorite_count INTEGER
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        COALESCE(COUNT(DISTINCT r.id), 0)::INTEGER as generate_count,
        COALESCE(COUNT(DISTINCT f.id), 0)::INTEGER as favorite_count
    FROM users u
    LEFT JOIN records r ON r.user_id = u.id
    LEFT JOIN favorites f ON f.user_id = u.id
    WHERE u.id = user_id_param
    GROUP BY u.id;
END;
$$ LANGUAGE plpgsql;

-- 授予执行权限（如果需要）
-- GRANT EXECUTE ON FUNCTION search_templates TO authenticated;
-- GRANT EXECUTE ON FUNCTION get_user_stats TO authenticated;

