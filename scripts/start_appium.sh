#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

APPIUM_HOST="${APPIUM_HOST:-127.0.0.1}"
APPIUM_PORT="${APPIUM_PORT:-4723}"
APPIUM_BIN="${APPIUM_BIN:-appium}"

RUNTIME_DIR="${PROJECT_ROOT}/logs/appium"
PID_FILE="${RUNTIME_DIR}/appium.pid"
LOG_FILE="${RUNTIME_DIR}/appium_server.log"

mkdir -p "$RUNTIME_DIR"

echo "[INFO] Starting Appium server..."

if ! command -v "$APPIUM_BIN" >/dev/null 2>&1; then
    echo "[ERROR] Appium executable not found."
    exit 1
fi

if [[ -f "$PID_FILE" ]]; then
    echo "[ERROR] Existing Appium PID file found."
    echo "[ERROR] Run stop_appium.sh before starting."
    exit 1
fi

if lsof -nP -iTCP:"$APPIUM_PORT" \
    -sTCP:LISTEN >/dev/null 2>&1; then

    echo "[ERROR] Port ${APPIUM_PORT} is already occupied."
    exit 1

fi

echo "[INFO] Appium version:"
"$APPIUM_BIN" --version

nohup "$APPIUM_BIN" \
    --address "$APPIUM_HOST" \
    --port "$APPIUM_PORT" \
    --log-timestamp \
    --log-no-colors \
    > "$LOG_FILE" 2>&1 < /dev/null &

APPIUM_PID=$!

PROCESS_STARTED="$(ps -p "$APPIUM_PID" -o lstart=)"

printf '%s\n%s\n' \
    "$APPIUM_PID" \
    "$PROCESS_STARTED" > "$PID_FILE"

echo "[INFO] Appium PID: ${APPIUM_PID}"
echo "[INFO] Appium log: ${LOG_FILE}"

if ! bash "${PROJECT_ROOT}/scripts/check_appium.sh"; then

    echo "[ERROR] Appium startup failed."

    tail -n 50 "$LOG_FILE" || true

    bash "${PROJECT_ROOT}/scripts/stop_appium.sh" || true

    exit 1

fi

if ! kill -0 "$APPIUM_PID" 2>/dev/null; then
    echo "[ERROR] Started Appium process is no longer running."
    exit 1
fi

echo "[SUCCESS] Appium server started successfully."