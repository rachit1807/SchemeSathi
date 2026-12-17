#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
api_port="${SCHEMESATHI_API_PORT:-8187}"
web_port="${SCHEMESATHI_WEB_PORT:-5187}"
python_bin="${SCHEMESATHI_PYTHON:-"${project_dir}/backend/.venv/bin/python"}"
url="http://localhost:${web_port}"
api_url="http://127.0.0.1:${api_port}"

if [[ ! -x "$python_bin" || ! -d "${project_dir}/frontend/node_modules" ]]; then
  printf '%s\n' 'Install the backend virtual environment and run npm ci in frontend. See README.md.' >&2
  exit 1
fi

cd "${project_dir}/backend"
CORS_ORIGINS="${url},http://127.0.0.1:${web_port}" \
  "$python_bin" -m uvicorn app.main:app --host 127.0.0.1 --port "$api_port" --reload &
api_pid=$!
web_pid=""
cleanup() {
  if [[ -n "$web_pid" ]]; then kill "$web_pid" 2>/dev/null || true; fi
  kill "$api_pid" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

for attempt in {1..30}; do
  if curl --noproxy '*' --max-time 1 --fail --silent "${api_url}/api/health" >/dev/null; then
    break
  fi
  if ! kill -0 "$api_pid" 2>/dev/null || [[ "$attempt" -eq 30 ]]; then
    printf 'The API did not start on %s. Check its Terminal output.\n' "$api_url" >&2
    exit 1
  fi
  sleep 1
done

cd "${project_dir}/frontend"
VITE_API_BASE="$api_url" node node_modules/vite/bin/vite.js --host 127.0.0.1 --port "$web_port" --strictPort &
web_pid=$!
for attempt in {1..20}; do
  if curl --noproxy '*' --max-time 1 --fail --silent "http://127.0.0.1:${web_port}" >/dev/null; then
    printf 'SchemeSathi is ready at %s\n' "$url"
    if [[ "${1:-}" == '--safari' ]]; then
      open -a Safari "$url"
    fi
    wait "$web_pid"
    exit $?
  fi
  if ! kill -0 "$web_pid" 2>/dev/null || [[ "$attempt" -eq 20 ]]; then
    printf 'The frontend did not start on %s. Check its Terminal output.\n' "$url" >&2
    exit 1
  fi
  sleep 1
done
