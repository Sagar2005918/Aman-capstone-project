#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then cp .env.example .env; echo "Created .env; change the demo passwords before sharing this machine."; fi
docker compose --env-file .env up --build -d --wait
echo "Open http://localhost:8090"
