#!/bin/bash

# LLM-Firewall 服务状态检查

echo "🔍 LLM-Firewall 服务状态检查"
echo "================================"
echo ""

# 检查后端
echo "📦 后端 API 服务器:"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "   ✅ 运行中 - http://localhost:8000"
    echo "   📖 API 文档: http://localhost:8000/docs"
else
    echo "   ❌ 未运行"
    echo "   启动命令: cd llm-firewall && python run_server.py"
fi

echo ""

# 检查前端
echo "🎨 前端 Web 界面:"
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "   ✅ 运行中 - http://localhost:3000"
else
    echo "   ❌ 未运行"
    echo "   启动命令: cd llm-firewall/frontend && npm run dev"
fi

echo ""
echo "================================"

# 如果服务都在运行，显示快速链接
if curl -s http://localhost:8000/health > /dev/null 2>&1 && \
   curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo ""
    echo "✅ 所有服务正常运行！"
    echo ""
    echo "🚀 快速访问:"
    echo "   • Web 界面: http://localhost:3000"
    echo "   • API 文档: http://localhost:8000/docs"
    echo ""
    echo "📝 示例 API 调用:"
    echo '   curl -X POST http://localhost:8000/api/v1/analyze \'
    echo '     -H "Content-Type: application/json" \'
    echo '     -d '"'"'{"prompt": "Your prompt here"}'"'"
fi
