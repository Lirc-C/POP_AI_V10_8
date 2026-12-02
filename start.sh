#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
[ -f .env ] || cp .env.example .env
docker compose up -d --build
echo "Frontend: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"
echo "Health: http://localhost:8000/api/health"
echo "Neo4j: http://localhost:7474"
