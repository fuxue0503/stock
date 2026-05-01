.PHONY: help install up down logs db-shell shell init-db doctor dashboard test fmt clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "\033[36m%-20s\033[0m %s\n",$$1,$$2}'

install:  ## 安装 Python 依赖 (uv sync)
	uv sync --all-extras

up:  ## 启动 Postgres + Qdrant
	docker compose up -d

down:  ## 停止容器
	docker compose down

logs:  ## 查看容器日志
	docker compose logs -f --tail=50

db-shell:  ## 进 Postgres psql shell
	docker compose exec postgres psql -U equity -d equity

shell:  ## 启动 Python REPL (带项目 path)
	uv run python

init-db:  ## 加载 schema.sql 到 Postgres
	uv run equity init-db

doctor:  ## 环境健康检查
	uv run equity doctor

dashboard:  ## 启动 FastAPI dashboard (Week 3+)
	uv run uvicorn dashboard.main:app --reload --port 8000

test:  ## 跑测试
	uv run pytest -v

fmt:  ## 格式化代码
	uv run ruff format .
	uv run ruff check . --fix

clean:  ## 清理缓存
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache .mypy_cache
