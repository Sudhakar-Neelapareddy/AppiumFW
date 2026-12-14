#!/usr/bin/env bash

set -euo pipefail

ADB_BIN="${ADB_BIN:-adb}"
DEVICE_IDS="${DEVICE_IDS:-}"
DEVICE_SELECTION="${DEVICE_SELECTION:-manual}"
PARALLEL_ENABLED="${PARALLEL_ENABLED:-false}"
WORKER_COUNT="${WORKER_COUNT:-1}"
APP_PACKAGE="${APP_PACKAGE:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && "${PYTHON_BIN:-python3}" -c 'from config.config_reader import config; print(config.get("android", "app_package"))')}"

fail() {
    echo "[ERROR] $*" >&2
    exit 1
}

echo "========================================"
echo " Android Device Preflight Validation"
echo "========================================"

# Validate ADB availability

command -v "$ADB_BIN" >/dev/null 2>&1 ||
    fail "ADB executable not found."

"$ADB_BIN" version

# Validate execution configuration

case "$PARALLEL_ENABLED" in
    true|false) ;;
    *) fail "PARALLEL_ENABLED must be true or false." ;;
esac

case "$DEVICE_SELECTION" in
    manual|auto) ;;
    *) fail "Invalid device selection mode." ;;
esac

if [[ "$PARALLEL_ENABLED" == "false" ]]; then
    WORKER_COUNT=1
fi

[[ "$WORKER_COUNT" =~ ^[1-9][0-9]*$ ]] ||
    fail "Worker count must be a positive integer."

# Discover connected devices

DEVICE_OUTPUT="$("$ADB_BIN" devices -l)"

echo "[INFO] Connected Android devices:"
echo "$DEVICE_OUTPUT"

AVAILABLE_DEVICES=()

while read -r SERIAL STATE DETAILS; do

    if [[ "$STATE" == "device" ]]; then
        AVAILABLE_DEVICES+=("$SERIAL")
    fi

done <<< "$DEVICE_OUTPUT"

if [[ "${#AVAILABLE_DEVICES[@]}" -eq 0 ]]; then
    fail "No authorized Android devices available."
fi

# Select execution devices

SELECTED_DEVICES=()

if [[ "$DEVICE_SELECTION" == "manual" ]]; then

    [[ -n "$DEVICE_IDS" ]] ||
        fail "DEVICE_IDS is required for manual selection."

    IFS=',' read -r -a SELECTED_DEVICES <<< "$DEVICE_IDS"

else

    while IFS= read -r SERIAL; do
        SELECTED_DEVICES+=("$SERIAL")
    done < <(
        printf '%s\n' "${AVAILABLE_DEVICES[@]}" |
        LC_ALL=C sort
    )

fi

if [[ "${#SELECTED_DEVICES[@]}" -lt "$WORKER_COUNT" ]]; then
    fail "Insufficient devices for requested worker count."
fi

# Validate selected devices

VALIDATED_DEVICES=()

for (( INDEX=0; INDEX<WORKER_COUNT; INDEX++ )); do

    DEVICE_ID="${SELECTED_DEVICES[$INDEX]}"

    [[ -n "$DEVICE_ID" ]] ||
        fail "Empty device ID detected."

    if [[ "${#VALIDATED_DEVICES[@]}" -gt 0 ]]; then
        for EXISTING_ID in "${VALIDATED_DEVICES[@]}"; do
            [[ "$EXISTING_ID" != "$DEVICE_ID" ]] ||
                fail "Duplicate device ID: $DEVICE_ID"
        done
    fi

    echo "----------------------------------------"
    echo "[INFO] Validating device: $DEVICE_ID"

    DEVICE_STATE="$(
        "$ADB_BIN" -s "$DEVICE_ID" get-state 2>/dev/null || true
    )"

    [[ "$DEVICE_STATE" == "device" ]] ||
        fail "Device unavailable or unauthorized: $DEVICE_ID"

    DEVICE_MODEL="$(
        "$ADB_BIN" -s "$DEVICE_ID" shell \
        getprop ro.product.model | tr -d '\r'
    )"

    ANDROID_VERSION="$(
        "$ADB_BIN" -s "$DEVICE_ID" shell \
        getprop ro.build.version.release | tr -d '\r'
    )"

    BOOT_COMPLETED="$(
        "$ADB_BIN" -s "$DEVICE_ID" shell \
        getprop sys.boot_completed | tr -d '\r'
    )"

    echo "[INFO] Model: $DEVICE_MODEL"
    echo "[INFO] Android version: $ANDROID_VERSION"

    [[ "$BOOT_COMPLETED" == "1" ]] ||
        fail "Android boot not completed: $DEVICE_ID"

    PACKAGE_PATH="$(
        "$ADB_BIN" -s "$DEVICE_ID" shell \
        pm path "$APP_PACKAGE" 2>/dev/null || true
    )"

    if [[ "$PACKAGE_PATH" != package:* ]]; then
        fail "Application not installed on $DEVICE_ID: $APP_PACKAGE"
    fi

    VALIDATED_DEVICES+=("$DEVICE_ID")

    echo "[SUCCESS] Application installed: $APP_PACKAGE"
    echo "[SUCCESS] Device validation passed: $DEVICE_ID"

done

echo "========================================"
echo "[SUCCESS] Android preflight checks passed."
echo "[INFO] Validated devices: ${#VALIDATED_DEVICES[@]}"
echo "========================================"