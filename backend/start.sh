#!/bin/bash
# REMSO Scouting startup script
# Render runs this from the backend/ directory (Root Directory = backend)
set -e

echo "==> Running seed_data.py..."
python seed_data.py

echo "==> Starting uvicorn..."
exec uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}"
