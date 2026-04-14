#!/bin/bash

# LLM-Firewall 单服务启动脚本
# 简化部署：只需要运行这个脚本

set -e

echo "🚀 LLM-Firewall 单服务启动"
echo "=============================="

cd "$(dirname "$0")"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 检查依赖
echo "📥 安装依赖..."
pip install -q fastapi uvicorn pydantic pydantic-settings openai

# 检查前端是否已构建
if [ ! -d "backend/static" ] || [ ! -f "backend/static/index.html" ]; then
    echo "🎨 首次运行，正在构建前端..."
    
    # 检查 npm
    if ! command -v npm &> /dev/null; then
        echo "⚠️  npm 未安装，跳过前端构建"
        echo "   Web 界面将在首次构建后可用"
    else
        # 构建前端
        python3 scripts/build_frontend.py
    fi
fi

# 初始化数据库
echo "🗄️  初始化数据库..."
python3 -c "from backend.db.migrations import run_migrations; run_migrations()"

echo ""
echo "=============================="
echo "✅ 启动完成！"
echo ""
echo "🌐 访问地址:"
echo "   • Web 界面: http://localhost:8000"
echo "   • API 文档: http://localhost:8000/docs"
echo ""
echo "🛑 按 Ctrl+C 停止服务"
echo "=============================="
echo ""

# 启动服务
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
