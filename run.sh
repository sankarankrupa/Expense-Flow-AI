#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
(cd backend && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt && .venv/bin/python -m uvicorn app.main:app --port 8000) &
trap 'kill $! 2>/dev/null' EXIT
cd frontend && npm install && npm run dev
