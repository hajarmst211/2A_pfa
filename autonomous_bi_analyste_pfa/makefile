BACKEND_DIR = backend

run-backend :
	uv run uvicorn main:app --app-dir $(BACKEND_DIR) --reload --host 0.0.0.0 --port 8000

run-frontend :
	cd frontend && npm run dev

run :
	make run-backend &
	make run-frontend

resolve :
	uv sync
	cd frontend && npm install

install-backend :
	uv sync

install-frontend :
	cd frontend && npm install

install :
	make install-backend && make install-frontend
