#!/usr/bin/env bash
# DSV AI Voice Assistant V1 - one-step start (macOS / Linux)
set -e
cd "$(dirname "$0")"
[ -f backend/.env ] || cp backend/.env.example backend/.env
if grep -q "OPENAI_API_KEY=sk-\.\.\." backend/.env; then
  echo "backend/.env-ல் OPENAI_API_KEY சேர்த்து மீண்டும் இயக்கவும்."; exit 1
fi
[ -d backend/.venv ] || python3 -m venv backend/.venv
. backend/.venv/bin/activate
pip install -q -r backend/requirements.txt
echo "App: http://localhost:8000"
(sleep 2; (open http://localhost:8000 || xdg-open http://localhost:8000) >/dev/null 2>&1) &
cd backend && python -m uvicorn main:app --port 8000
