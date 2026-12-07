.PHONY: up down build logs migrate seed test lint clean

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f

build:
	docker compose build

migrate:
	docker compose exec backend alembic upgrade head

seed:
	docker compose exec backend python -m scripts.seed

test-backend:
	docker compose exec backend pytest -v

test-frontend:
	docker compose exec frontend npm test -- --run

lint:
	docker compose exec backend ruff check app tests scripts
	docker compose exec frontend npm run lint

clean:
	docker compose down -v --remove-orphans
