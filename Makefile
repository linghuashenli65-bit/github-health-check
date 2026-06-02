.PHONY: dev-backend dev-frontend test-backend test-frontend

dev-backend:
	cd backend && uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd frontend && npx vite --port 5173

test-backend:
	cd backend && python -m pytest tests/ -v

test-frontend:
	cd frontend && npx vitest run

install-backend:
	cd backend && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-build:
	docker compose build
