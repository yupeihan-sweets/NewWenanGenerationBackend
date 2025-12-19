#!/bin/bash
# 启动 FastAPI 应用

cd "$(dirname "$0")"
source venv/bin/activate

echo "🚀 启动 FastAPI 应用..."
echo "📖 API 文档: http://localhost:8000/docs"
echo "📖 ReDoc: http://localhost:8000/redoc"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

