# Guide Docker pour les Tests

Ce document explique comment utiliser Docker pour exécuter les tests de dblinter.

## 🚀 Démarrage rapide

### Option 1 : Tests avec Docker Compose (Recommandé)

```bash
# Lancer tous les tests dans Docker
make test-docker

# Ou directement avec docker-compose
docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

### Option 2 : Tests locaux avec testcontainers

```bash
# Les tests démarrent automatiquement des containers PostgreSQL
make test-local

# Ou directement
poetry run pytest -v tests/
```

## 📋 Commandes disponibles

### Tests

```bash
# Lance tous les tests dans Docker
make test-docker

# Lance un test spécifique
make test-docker-specific TEST=tests/test_main.py

# Lance les tests localement (avec testcontainers)
make test-local

# Lance les tests avec rapport de couverture
make test-cov
```

### Gestion des containers

```bash
# Démarre uniquement les bases PostgreSQL
make docker-up

# Arrête tous les containers
make docker-down

# Nettoie containers et volumes
make docker-clean

# Affiche les logs
make docker-logs
```

### Développement

```bash
# Ouvre un shell dans le container de test
make shell

# Installe les dépendances
make install

# Formate le code
make format

# Vérifie le formatage
make check-format

# Lint le code
make lint
```

### Nettoyage

```bash
# Nettoie les fichiers générés
make clean
```

## 🏗️ Architecture

### Services Docker

Le fichier `docker-compose.test.yml` définit 3 services :

1. **postgres** (PostgreSQL 14) - Port 5432
   - Image : `postgres:14`
   - Base de test principale

2. **postgres-12** (PostgreSQL 12) - Port 5433
   - Image : `postgres:12`
   - Pour les tests de compatibilité

3. **dblinter-test** - Container de test
   - Build depuis `Dockerfile.test`
   - Execute pytest avec toutes les dépendances

### Variables d'environnement

```bash
# Pour personnaliser les arguments pytest
PYTEST_ARGS="-v -k test_schema" make test-docker

# Exemples :
PYTEST_ARGS="-v tests/test_main.py" make test-docker
PYTEST_ARGS="--cov=dblinter tests/" make test-docker
```

## 🔧 Configuration

### Dockerfile.test

Le `Dockerfile.test` :
- Utilise Python 3.12
- Installe Poetry et toutes les dépendances (y compris dev)
- Configure l'environnement pour les tests
- Monte le code source en volume pour le développement

### docker-compose.test.yml

Configure :
- Les bases PostgreSQL avec healthchecks
- Le container de test avec les bonnes variables d'env
- Les volumes pour persister les données entre les runs

## 🐛 Debugging

### Accéder à une base PostgreSQL de test

```bash
# Démarrer les bases
make docker-up

# Se connecter à PostgreSQL 14
docker exec -it dblinter-test-postgres psql -U postgres

# Se connecter à PostgreSQL 12
docker exec -it dblinter-test-postgres-12 psql -U postgres
```

### Exécuter des commandes dans le container de test

```bash
# Ouvrir un shell
make shell

# Puis dans le container :
pytest -v tests/test_main.py
python -m dblinter --help
```

### Voir les logs

```bash
# Logs de tous les services
make docker-logs

# Logs d'un service spécifique
docker-compose -f docker-compose.test.yml logs -f postgres
```

## 📝 Notes

- Les tests utilisent **testcontainers** par défaut pour une isolation complète
- Docker Compose est utile pour :
  - Debugger avec des bases persistantes
  - CI/CD
  - Développement avec des bases stables
- Les volumes Docker persistent les données entre les exécutions

## 🔄 Workflow typique

```bash
# 1. Développement avec tests rapides (testcontainers)
make test-local

# 2. Vérifier dans un environnement isolé
make test-docker

# 3. Debugger un test spécifique
make shell
pytest -v tests/rules/S001/test_SchemaWithDefaultRoleNotGranted.py

# 4. Nettoyer avant de committer
make format
make lint
make clean
```

## 💡 Astuces

- **Tests rapides** : `make test-local` (plus rapide, utilise testcontainers)
- **Tests reproductibles** : `make test-docker` (environnement isolé)
- **Debug interactif** : `make shell` puis exécutez vos commandes
- **Bases persistantes** : `make docker-up` puis connectez-vous pour inspecter

## 🆘 Aide

```bash
# Affiche toutes les commandes disponibles
make help
```
