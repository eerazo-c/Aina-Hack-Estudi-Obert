COMPOSE = docker compose
BACKEND_SERVICE = backend
FRONTEND_SERVICE = frontend
WORKER_SERVICE = worker


help:
	@echo "Comandos disponibles:"
	@echo "  make up          - Levanta backend, worker, frontend y redis en segundo plano"
	@echo "  make build       - Reconstruye imágenes (tras cambiar package.json o requirements.txt)"
	@echo "  make down        - Detiene y elimina los contenedores"
	@echo "  make logs        - Muestra los logs de todos los servicios en tiempo real"
	@echo "  make logs-back   - Muestra solo los logs de FastAPI"
	@echo "  make logs-worker - Muestra solo los logs del worker RQ"
	@echo "  make logs-front  - Muestra solo los logs de Vite/React"
	@echo "  make shell-back  - Abre terminal bash en el backend"
	@echo "  make shell-front - Abre terminal bash en el frontend (para instalar paquetes npm)"
	@echo "  make install-front pkg=name - make install-front pkg=nombre-paquete "
	@echo "  make clean       - Limpieza profunda de contenedores y volúmenes"

up:
	mkdir -p data
	$(COMPOSE) up -d

build:
	mkdir -p data
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) restart $(BACKEND_SERVICE) $(WORKER_SERVICE) $(FRONTEND_SERVICE)

logs:
	$(COMPOSE) logs -f

logs-back:
	$(COMPOSE) logs -f $(BACKEND_SERVICE)

logs-worker:
	$(COMPOSE) logs -f $(WORKER_SERVICE)

logs-front:
	$(COMPOSE) logs -f $(FRONTEND_SERVICE)

shell-back:
	$(COMPOSE) exec $(BACKEND_SERVICE) /bin/bash

shell-front:
	$(COMPOSE) exec $(FRONTEND_SERVICE) /bin/bash

ps:
	$(COMPOSE) ps

clean:
	$(COMPOSE) down -v --remove-orphans

install-front:
	$(COMPOSE) exec $(FRONTEND_SERVICE) npm install $(pkg)

.PHONY: help up build down restart logs logs-back logs-worker logs-front shell-back shell-front install-front ps clean
