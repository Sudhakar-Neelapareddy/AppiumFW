#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PID_FILE="${PROJECT_ROOT}/logs/appium/appium.pid"

echo "[INFO] Stopping Appium server..."

if [[ ! -f "$PID_FILE" ]]; then

    echo "[INFO] No managed Appium server found."
    exit 0

fi

APPIUM_PID="$(sed -n '1p' "$PID_FILE")"
EXPECTED_START="$(sed -n '2p' "$PID_FILE")"

if [[ ! "$APPIUM_PID" =~ ^[0-9]+$ ]] ||
   [[ "$APPIUM_PID" -le 1 ]]; then

    echo "[ERROR] Invalid Appium PID."
    exit 1

fi

if ! kill -0 "$APPIUM_PID" 2>/dev/null; then

    echo "[INFO] Appium server is already stopped."
    rm -f "$PID_FILE"
    exit 0

fi

ACTUAL_START="$(ps -p "$APPIUM_PID" -o lstart=)"
PROCESS_COMMAND="$(ps -p "$APPIUM_PID" -o command=)"

if [[ -z "$EXPECTED_START" ]] ||
   [[ "$EXPECTED_START" != "$ACTUAL_START" ]] ||
   [[ "$PROCESS_COMMAND" != *appium* ]]; then

    echo "[ERROR] Process identity mismatch."
    echo "[ERROR] Refusing to terminate an unrelated process."
    exit 1

fi

kill -TERM "$APPIUM_PID"

for (( attempt=1; attempt<=15; attempt++ )); do

    if ! kill -0 "$APPIUM_PID" 2>/dev/null; then

        rm -f "$PID_FILE"

        echo "[SUCCESS] Appium server stopped."
        exit 0

    fi

    sleep 1

done

echo "[ERROR] Appium did not stop within 15 seconds."
echo "[ERROR] Manual investigation required."

exit 1