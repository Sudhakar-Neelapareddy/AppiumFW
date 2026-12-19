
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

[[ "$APPLICATION" =~ ^[a-z][a-z0-9_]{0,63}$ && -f "config/applications/$APPLICATION.ini" ]] || fail "Unknown application profile."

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

# Resolve one exact device list before launching pytest, including automatic selection.
[[ "$EXECUTION_PROVIDER" == local ]] || fail "CI runtime supports local execution only."
if [[ "$DEVICE_SELECTION" == auto ]]; then
    [[ -z "$DEVICE_IDS" ]] || fail "Automatic selection requires empty DEVICE_IDS."
    DEVICE_IDS="$(adb devices | awk -v kind="$DEVICE_TYPE" '$2 == "device" && (kind == "auto" || (kind == "emulator" && $1 ~ /^emulator-/) || (kind == "physical" && $1 !~ /^emulator-/)) {print $1}' | LC_ALL=C sort | head -n "$WORKER_COUNT" | paste -sd ',' -)"
fi
[[ "$DEVICE_IDS" =~ ^[a-zA-Z0-9_.:-]+(,[a-zA-Z0-9_.:-]+)*$ ]] || fail "Invalid or missing device IDs."
IFS=',' read -r -a selected <<< "$DEVICE_IDS"
[[ "${#selected[@]}" == "$WORKER_COUNT" ]] || fail "Exactly one device per worker is required."
for serial in "${selected[@]}"; do
    case "$DEVICE_TYPE:$serial" in
        physical:emulator-*) fail "Physical selection includes an emulator." ;;
        emulator:*) [[ "$serial" == emulator-* ]] || fail "Emulator selection includes a physical device." ;;
    esac
done
# Replace preview selection arguments with the exact validated list.
resolved_args=()
for arg in "${PYTEST_ARGS[@]}"; do
    case "$arg" in
        --device=*|--device-ids=*|--device-selection=*) ;;
        *) resolved_args+=("$arg") ;;
    esac
done
PYTEST_ARGS=("${resolved_args[@]}")
DEVICE_SELECTION=manual
if [[ "$PARALLEL_ENABLED" == true ]]; then
    PYTEST_ARGS+=("--device-selection=manual" "--device-ids=$DEVICE_IDS")
else
    PYTEST_ARGS+=("--device=$DEVICE_IDS")
fi
export PYTHON_BIN AI_ENABLED DEVICE_IDS DEVICE_SELECTION PARALLEL_ENABLED WORKER_COUNT
export APP_PACKAGE="$("$PYTHON_BIN" -c 'import sys; from config.config_reader import config; config.load_configuration(environment=sys.argv[1], application=sys.argv[2]); print(config.get("android", "app_package"))' "$ENVIRONMENT" "$APPLICATION")"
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
reports=(reports/"$APPLICATION"/json/*/execution_results_*.json reports/"$APPLICATION"/json/execution_results_*.json)
if [[ ${#reports[@]} == 1 ]]; then
    "$PYTHON_BIN" -m ai summary --report "${reports[0]}" --app "$APPLICATION" ||
        echo "WARNING: summary generation failed (test status unchanged)."
    if "$PYTHON_BIN" -m ai defects --report "${reports[0]}" --app "$APPLICATION"; then
        "$PYTHON_BIN" -m defect_tracking.ci --report "${reports[0]}" --app "$APPLICATION" ||
            echo "WARNING: Defect Excel export skipped or failed (test status unchanged)."
    else
        echo "WARNING: defects generation failed (test status unchanged)."
    fi
else
    echo "WARNING: Expected one execution JSON; skipping local summaries."
fi
html=(reports/"$APPLICATION"/html/*/execution_results_*.html reports/"$APPLICATION"/html/execution_results_*.html)
if [[ ${#html[@]} == 1 ]]; then
    cp "${html[0]}" "$(dirname "${html[0]}")/index.html"
fi
exit "$result"
