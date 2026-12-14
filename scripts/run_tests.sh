
#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$PROJECT_ROOT"

PYTHON_BIN="${PYTHON_BIN:-$PROJECT_ROOT/.venv/bin/python}"

EXECUTION_MODE="${EXECUTION_MODE:-static}"
ENVIRONMENT="${ENVIRONMENT:-qa}"
APPLICATION="${APPLICATION:-cashify}"
TEST_SUITE="${TEST_SUITE:-smoke}"
EXECUTION_PROVIDER="${EXECUTION_PROVIDER:-local}"

DEVICE_TYPE="${DEVICE_TYPE:-auto}"
DEVICE_SELECTION="${DEVICE_SELECTION:-manual}"
DEVICE_IDS="${DEVICE_IDS:-}"

PARALLEL_ENABLED="${PARALLEL_ENABLED:-false}"
WORKER_COUNT="${WORKER_COUNT:-1}"
RETRY_ENABLED="${RETRY_ENABLED:-false}"
RECORDING_ENABLED="${RECORDING_ENABLED:-true}"
AI_ENABLED="${AI_ENABLED:-false}"

fail() {
    echo "ERROR: $1" >&2
    exit 1
}

validate_boolean() {
    case "$2" in
        true|false) ;;
        *) fail "$1 must be true or false." ;;
    esac
}

case "$EXECUTION_MODE" in
    static|automation) ;;
    *) fail "Unsupported execution mode." ;;
esac

case "$ENVIRONMENT" in
    qa|staging) ;;
    *) fail "Unsupported environment: $ENVIRONMENT" ;;
esac

case "$TEST_SUITE" in
    smoke|sanity|regression|functional|e2e|all) ;;
    *) fail "Unsupported test suite: $TEST_SUITE" ;;
esac

case "$EXECUTION_PROVIDER" in
    local|lambdatest) ;;
    *)
        fail "Unsupported execution provider."
        ;;
esac

case "$DEVICE_TYPE" in
    physical|emulator|auto) ;;
    *) fail "Unsupported device type." ;;
esac

case "$DEVICE_SELECTION" in
    manual|auto) ;;
    *) fail "Unsupported device selection strategy." ;;
esac

validate_boolean "PARALLEL_ENABLED" "$PARALLEL_ENABLED"
validate_boolean "RETRY_ENABLED" "$RETRY_ENABLED"
validate_boolean "RECORDING_ENABLED" "$RECORDING_ENABLED"
validate_boolean "AI_ENABLED" "$AI_ENABLED"

[[ "$WORKER_COUNT" =~ ^[1-9][0-9]*$ ]] ||
    fail "WORKER_COUNT must be a positive integer."

if [[ "$PARALLEL_ENABLED" == "false" &&
      "$WORKER_COUNT" != "1" ]]; then
    fail "Sequential execution requires one worker."
fi

if [[ "$AI_ENABLED" == "true" ]]; then
    fail "AI integration is pending."
fi

[[ -x "$PYTHON_BIN" ]] ||
    fail "Python executable not found: $PYTHON_BIN"

[[ "$APPLICATION" == "cashify" ]] || fail "Only Cashify suite is registered."

if [[ "$TEST_SUITE" == "all" ]]; then
    MARKER_EXPRESSION="mobile and not framework"
else
    MARKER_EXPRESSION="mobile and $TEST_SUITE and not framework"
fi

PYTEST_ARGS=(
    -m "$MARKER_EXPRESSION"
    "--app=$APPLICATION"
    "--env=$ENVIRONMENT"
    "--provider=$EXECUTION_PROVIDER"
    "--parallel=$PARALLEL_ENABLED"
    "--workers=$WORKER_COUNT"
    "--retry=$RETRY_ENABLED"
    "--recording=$RECORDING_ENABLED"
    "--junitxml=reports/$APPLICATION/junit/results.xml"
)

if [[ "$EXECUTION_PROVIDER" == "lambdatest" ]]; then
    [[ -z "$DEVICE_IDS" ]] || fail "Cloud preview rejects local device IDs."
    LT_MAX_WORKERS="${LT_MAX_WORKERS:-1}"
    [[ "$LT_MAX_WORKERS" =~ ^[1-9][0-9]*$ ]] || fail "Invalid cloud worker allowance."
    [[ "$WORKER_COUNT" -le "$LT_MAX_WORKERS" ]] || fail "Cloud worker allowance exceeded."
elif [[ "$PARALLEL_ENABLED" == "true" ]]; then

    PYTEST_ARGS+=(
        "--device-selection=$DEVICE_SELECTION"
    )

    if [[ -n "$DEVICE_IDS" ]]; then
        PYTEST_ARGS+=(
            "--device-ids=$DEVICE_IDS"
        )
    fi

else

    if [[ "$DEVICE_IDS" == *,* ]]; then
        fail "Sequential execution accepts only one device."
    fi

    if [[ -n "$DEVICE_IDS" ]]; then
        PYTEST_ARGS+=(
            "--device=$DEVICE_IDS"
        )
    fi

fi

echo "========================================"
echo "Automation Execution Configuration"
echo "========================================"
echo "Execution Mode     : $EXECUTION_MODE"
echo "Environment        : $ENVIRONMENT"
echo "Application        : $APPLICATION"
echo "Test Suite         : $TEST_SUITE"
echo "Execution Provider : $EXECUTION_PROVIDER"
echo "Device Type        : $DEVICE_TYPE"
echo "Device Selection   : $DEVICE_SELECTION"
echo "Device IDs         : ${DEVICE_IDS:-Configured default}"
echo "Parallel Execution : $PARALLEL_ENABLED"
echo "Worker Count       : $WORKER_COUNT"
echo "Retry Enabled      : $RETRY_ENABLED"
echo "Recording Enabled  : $RECORDING_ENABLED"
echo "AI Enabled         : $AI_ENABLED"
echo "========================================"

printf 'Generated command: '
printf '%q ' "$PYTHON_BIN" -m pytest "${PYTEST_ARGS[@]}"
printf '\n'

if [[ "$EXECUTION_MODE" == "static" ]]; then
    echo "Execution command generated successfully."
    echo "Business test execution is disabled."
    exit 0
fi

fail "Runtime execution will be enabled after provider and device integration."
