.PHONY: up down restart logs status clean test init

# 启动所有基础服务
up:
	docker compose up -d

# 停止所有服务
down:
	docker compose down

# 重启所有服务
restart: down up

# 查看日志
logs:
	docker compose logs -f

# 查看服务状态
status:
	docker compose ps

# 清理所有数据卷（危险操作）
clean:
	docker compose down -v

# 运行测试
test:
	PYTHONPATH=. python -m pytest tests/ -v --tb=short -k "not evaluation"

# 初始化数据库
init-db:
	docker compose exec mysql mysql -uroot -ppassword -e "CREATE DATABASE IF NOT EXISTS agent_chat CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 一键启动（初始化 + 运行）
start: init-db
	PYTHONPATH=. python start.py

# 安装依赖
install:
	pip install -r requirements-minimal.txt

# 运行社区聚类（图构建后使用）
cluster:
	PYTHONPATH=. python scripts/run_community_clustering.py
