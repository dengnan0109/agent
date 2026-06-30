#!/bin/bash
# ==================================================
# Ragent AI 快速启动脚本 (Windows Git Bash 适用)
# ==================================================
set -e

echo "===== Ragent AI 快速启动 ====="
echo ""

# 1. 检查 .env 文件
if [ ! -f .env ]; then
    echo "[ERROR] .env 文件不存在，请先创建"
    exit 1
fi
echo "[1/4] ✅ .env 配置文件已就绪"

# 2. 启动 Docker 基础设施
echo "[2/4] 🐳 启动 Docker 基础设施 (Milvus + Neo4j + MySQL + Redis)..."
docker compose up -d

echo "    等待服务就绪 (约 30 秒)..."
sleep 10

# 验证核心服务
for svc in milvus-standalone ragent-neo4j ragent-mysql ragent-redis; do
    if docker compose ps | grep -q "$svc.*healthy"; then
        echo "    ✅ $svc 健康"
    else
        echo "    ⚠️  $svc 正在启动中..."
    fi
done

# 3. 创建数据库（如不存在）
echo "[3/4] 🗄️  检查 MySQL 数据库..."
docker compose exec -T mysql mysql -uroot -ppassword -e "CREATE DATABASE IF NOT EXISTS agent_chat CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" 2>/dev/null || echo "    数据库已存在或稍后会自动创建"
echo "    ✅ 数据库就绪"

# 4. 启动应用
echo "[4/4] 🚀 启动 Ragent AI 后端服务..."
echo ""
echo "================================================"
echo "  前端页面:  http://127.0.0.1:8000/"
echo "  API 文档:  http://127.0.0.1:8000/docs"
echo "  Neo4j:     http://localhost:7474"
echo "================================================"
echo ""

PYTHONPATH=. python start.py
