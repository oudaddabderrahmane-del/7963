.PHONY: all build up down dev test lint clean deploy infra destroy help

SERVICES = auth-service user-service rider-service company-service feed-service search-service media-service ai-service notification-service live-service monetization-service social-service
PORTS = 8001 8002 8003 8004 8005 8006 8007 8008 8009 8010 8011 8012
REGISTRY ?= 7963
TAG ?= latest

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

all: build up ## Build and start all services

build: ## Build all Docker images
	@echo "Building common library..."
	cd services/common && pip install -e .
	@for service in $(SERVICES); do \
		echo "Building $$$service..."; \
		cd services/$$service && docker build -t $(REGISTRY)/$$service:$(TAG) .; \
	done
	@echo "Building frontend..."
	docker build -t $(REGISTRY)/frontend:$(TAG) -f frontend/Dockerfile frontend/
	@echo "All images built successfully"

buildx: ## Build multi-arch images (amd64 + arm64) for production
	@for service in $(SERVICES); do \
		echo "Building $$$service (multi-arch)..."; \
		docker buildx build --platform linux/amd64,linux/arm64 \
			-t $(REGISTRY)/$$service:$(TAG) \
			-t $(REGISTRY)/$$service:$(shell git rev-parse --short HEAD) \
			--push services/$$service/; \
	done

up: ## Start all services with docker-compose
	docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d

down: ## Stop all services
	docker compose -f docker-compose.yml -f docker-compose.prod.yml down

dev: ## Start development environment
	docker compose -f docker-compose.yml up -d postgres redis
	cd frontend && npm run dev &
	cd app && uvicorn main:app --reload --port 8000 &

test: ## Run all tests
	cd services && python -m pytest tests/ -v --cov=. --cov-report=term-missing

lint: ## Run all linters
	cd services && ruff check . && mypy .
	cd frontend && npm run lint
	cd infra && terraform fmt -check -recursive

clean: ## Clean all build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null
	find . -type d -name node_modules -exec rm -rf {} + 2>/dev/null
	find . -type d -name .next -exec rm -rf {} + 2>/dev/null
	find . -type d -name dist -exec rm -rf {} + 2>/dev/null
	rm -rf .coverage coverage htmlcov

deploy: ## Deploy to Kubernetes via ArgoCD
	@echo "Deploying to Kubernetes via ArgoCD..."
	kubectl apply -f infra/k8s/namespaces/
	kubectl apply -f infra/k8s/configmaps/
	kubectl apply -f infra/k8s/secrets/
	kubectl apply -f infra/k8s/deployments/
	kubectl apply -f infra/k8s/services/
	kubectl apply -f infra/k8s/hpa/
	kubectl apply -f infra/k8s/pdb/
	kubectl apply -f infra/k8s/network/
	@echo "All K8s manifests applied. Run 'kubectl get pods -n 7963-platform -w' to monitor."

infra: ## Deploy infrastructure with Terraform
	cd infra/terraform && terraform init && terraform apply -var-file=env/prod.tfvars

destroy: ## Destroy all infrastructure (CAUTION)
	cd infra/terraform && terraform destroy -var-file=env/prod.tfvars

logs: ## Tail logs from all services
	docker compose -f docker-compose.yml -f docker-compose.prod.yml logs -f

ps: ## Show running services
	docker compose -f docker-compose.yml -f docker-compose.prod.yml ps

seed: ## Seed database with initial data
	@echo "Seeding database..."
	cd app && python scripts/seed.py

migrate: ## Run database migrations
	@echo "Running migrations..."
	cd app && alembic upgrade head

freeze: ## Freeze Python dependencies
	pip freeze > requirements.txt

status: ## Show platform status
	@echo "=== 7963 Platform Status ==="
	@docker compose -f docker-compose.yml -f docker-compose.prod.yml ps --format "table {{.Service}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || docker compose ls
