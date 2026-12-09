#!/usr/bin/env bash

set -euo pipefail

APPIUM_HOST="${APPIUM_HOST:-127.0.0.1}"
APPIUM_PORT="${APPIUM_PORT:-4723}"
APPIUM_STARTUP_TIMEOUT="${APPIUM_STARTUP_TIMEOUT:-60}"

APPIUM_URL="http://${APPIUM_HOST}:${APPIUM_PORT}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "[INFO] Checking Appium server: ${APPIUM_URL}"

START_TIME=$SECONDS

while (( SECONDS - START_TIME < APPIUM_STARTUP_TIMEOUT )); do

    if curl --silent --fail \
        --connect-timeout 2 \
        --max-time 3 \
        "${APPIUM_URL}/status" |
        "$PYTHON_BIN" -c '
import json
import sys

try:
    response = json.load(sys.stdin)
    sys.exit(0 if response.get("value", {}).get("ready") is True else 1)
except (ValueError, TypeError, AttributeError):
    sys.exit(1)
'; then

        echo "[SUCCESS] Appium server is ready."
        exit 0

    fi

    echo "[INFO] Waiting for Appium server..."
    sleep 2

done

echo "[ERROR] Appium server readiness timeout."
exit 1