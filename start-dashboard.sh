#!/bin/bash
# 一人公司 Dashboard 启动脚本
cd ~/workspace/one-person-ai-company/dashboard
pkill -9 -f "next dev" 2>/dev/null
sleep 1
rm -rf .next
echo "🚀 启动 Dashboard..."
npm run dev
