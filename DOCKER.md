# Docker Development Setup

This project uses Docker Compose with the official ERPNext image for local development on macOS.

## Requirements

- Docker-compatible runtime: Docker Desktop, Colima, or OrbStack.
- Docker Compose plugin available as `docker compose`.

For a lighter macOS setup with Colima:

```bash
brew install colima docker docker-compose
colima start --cpu 4 --memory 8 --disk 80
```

## Start ERPNext

From this repository:

```bash
./scripts/dev-up.sh
```

The first run downloads ERPNext, starts MariaDB/Redis, creates the site, installs ERPNext, and runs migrations.

Open:

```text
http://localhost:8080
```

Login:

```text
Administrator / admin
```

## Stop

```bash
./scripts/dev-down.sh
```

This keeps Docker volumes. Do not use `docker compose down -v` unless you want to delete the database and site.

## Run Bench Commands

```bash
./scripts/bench.sh --site testing-paas.localhost list-apps
./scripts/bench.sh --site testing-paas.localhost migrate
./scripts/bench.sh --site testing-paas.localhost clear-cache
```

## Install PAAS Client App

After ERPNext is running:

```bash
./scripts/install-paas-app.sh
```

This mounts `apps/paas_client` into the ERPNext containers, installs the app on the configured site, runs migrations, clears cache, and restarts services.
