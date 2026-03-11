.PHONY: help test test-docker test-local build-test docker-up docker-down docker-clean lint format check-format

help: ## Affiche cette aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Tests locaux
test-local: ## Lance les tests localement (utilise testcontainers)
	poetry run pytest -v tests/

test-cov: ## Lance les tests avec couverture
	poetry run pytest --cov=dblinter --cov-report=html --cov-report=term tests/

# Tests Docker
build-test: ## Build l'image Docker de test
	docker-compose -f docker-compose.test.yml build dblinter-test

test-docker: ## Lance les tests dans Docker
	docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from dblinter-test

test-docker-specific: ## Lance un test spécifique dans Docker (utiliser: make test-docker-specific TEST=tests/test_main.py)
	docker-compose -f docker-compose.test.yml run --rm dblinter-test pytest -v $(TEST)

# Gestion Docker
docker-up: ## Démarre les bases PostgreSQL de test
	docker-compose -f docker-compose.test.yml up -d postgres postgres-12

docker-down: ## Arrête les containers de test
	docker-compose -f docker-compose.test.yml down

docker-clean: ## Nettoie les containers et volumes de test
	docker-compose -f docker-compose.test.yml down -v

docker-logs: ## Affiche les logs des containers
	docker-compose -f docker-compose.test.yml logs -f

# Qualité du code
lint: ## Vérifie le code avec pylint et ruff
	poetry run pylint dblinter/
	poetry run ruff check dblinter/

format: ## Formate le code avec black et isort
	poetry run black dblinter/ tests/
	poetry run isort dblinter/ tests/

check-format: ## Vérifie le formatage sans modifier
	poetry run black --check dblinter/ tests/
	poetry run isort --check-only dblinter/ tests/

# Développement
install: ## Installe les dépendances
	poetry install

shell: ## Ouvre un shell dans le container de test
	docker-compose -f docker-compose.test.yml run --rm dblinter-test /bin/bash

# Nettoyage
clean: ## Nettoie les fichiers générés
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf htmlcov/ .coverage .pytest_cache/ dist/ build/
