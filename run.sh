#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${MARKITDOWN_PORT:-8765}"

cd "$PROJECT_DIR"

PYTHON_BIN="python3"
if [ -x "$PROJECT_DIR/.venv/bin/python" ]; then
    PYTHON_BIN="$PROJECT_DIR/.venv/bin/python"
fi

if command -v lsof >/dev/null 2>&1 && ! lsof -i :"$PORT" >/dev/null 2>&1; then
    nohup "$PYTHON_BIN" "$PROJECT_DIR/webapp.py" >/tmp/markitdown-web.log 2>&1 &
    for _ in {1..20}; do
        if curl -s "http://127.0.0.1:$PORT" >/dev/null 2>&1; then
            break
        fi
        sleep 0.3
    done
fi

if command -v open >/dev/null 2>&1; then
    open "http://127.0.0.1:$PORT/"
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "http://127.0.0.1:$PORT/"
else
    echo "MarkItDown Web UI running at http://127.0.0.1:$PORT/"
fi
