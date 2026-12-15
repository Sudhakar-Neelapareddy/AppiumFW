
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
    smoke|sanity|regression|functional|e2e|positive|negative|home|sell|buy|repair|search|location|validation|framework|all) ;;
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



[[ -x "$PYTHON_BIN" ]] ||
    fail "Python executable not found: $PYTHON_BIN"

[[ "$APPLICATION" == "cashify" ]] || fail "Only Cashify suite is registered."

PYTEST_ARGS=(
    "--suite=$TEST_SUITE"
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

# Initial CI runtime is deliberately limited to the validated local sequential path.
[[ "$EXECUTION_PROVIDER" == local && "$PARALLEL_ENABLED" == false ]] ||
    fail "CI runtime currently supports local sequential execution only."
[[ "$DEVICE_SELECTION" == manual && -n "$DEVICE_IDS" ]] ||
    fail "Specify one authorized device ID using manual selection."
case "$DEVICE_TYPE:$DEVICE_IDS" in
    physical:emulator-*|emulator:*)
        if [[ "$DEVICE_TYPE" == physical || "$DEVICE_IDS" != emulator-* ]]; then
            fail "Device type does not match selected ID."
        fi ;;
esac
export PYTHON_BIN AI_ENABLED DEVICE_IDS DEVICE_SELECTION PARALLEL_ENABLED WORKER_COUNT
bash scripts/validate_devices.sh
# Use an externally started, dedicated local Appium server; never kill an existing server.
export APPIUM_HOST=127.0.0.1 APPIUM_PORT=4723
bash scripts/check_appium.sh
PYTEST_ARGS+=("--appium-url=http://127.0.0.1:4723")
mkdir -p artifacts/ci
touch artifacts/ci/runtime-started
set +e
"$PYTHON_BIN" -m pytest "${PYTEST_ARGS[@]}"
result=$?
set -e
printf '%s\n' "$result" > artifacts/ci/pytest-exit-code.txt
# Workspace is fresh in Jenkins. Refuse ambiguous reports rather than choosing stale evidence.
shopt -s nullglob
reports=(reports/"$APPLICATION"/json/execution_results_*.json)
if [[ ${#reports[@]} == 1 ]]; then
    for task in summary defects; do
        "$PYTHON_BIN" -m ai "$task" --report "${reports[0]}" --output reports/ai_drafts ||
            echo "WARNING: $task generation failed (test status unchanged)."
    done
else
    echo "WARNING: Expected one execution JSON; skipping local summaries."
fi
html=(reports/"$APPLICATION"/html/execution_results_*.html)
if [[ ${#html[@]} == 1 ]]; then
    cp "${html[0]}" "reports/$APPLICATION/html/index.html"
fi
exit "$result"
