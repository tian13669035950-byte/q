#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ -f .env ]; then
  set -a
  . ./.env
  set +a
fi

export PORT="${PORT:-8000}"
export STRICT_PROXY="${STRICT_PROXY:-1}"
export CONFIG_DB_PATH="${CONFIG_DB_PATH:-$PWD/config/vertex_proxy.db}"

python3 -m pip install -r requirements.txt
python3 - <<'PY'
from proxy_manager.storage import init_db, describe_database
init_db()
print(describe_database())
PY
exec python3 main.py
