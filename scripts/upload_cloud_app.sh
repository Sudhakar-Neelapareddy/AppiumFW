
#!/usr/bin/env bash

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PYTHON_BIN="${PYTHON_BIN:-$PROJECT_ROOT/.venv/bin/python}"

APP_FILE="${1:-}"
APP_NAME="${2:-}"

UPLOAD_URL="https://manual-api.lambdatest.com/app/upload/realDevice"

fail() {
    echo "ERROR: $1" >&2
    exit 1
}

[[ -n "${LT_USERNAME:-}" ]] ||
    fail "LT_USERNAME is not configured."

[[ -n "${LT_ACCESS_KEY:-}" ]] ||
    fail "LT_ACCESS_KEY is not configured."

[[ -n "$APP_FILE" ]] ||
    fail "Provide the application file path."

[[ -f "$APP_FILE" ]] ||
    fail "Application file not found."

[[ -x "$PYTHON_BIN" ]] ||
    fail "Python executable not found."

case "$APP_FILE" in
    *.apk|*.aab) ;;
    *) fail "Unsupported Android application format." ;;
esac

if [[ -z "$APP_NAME" ]]; then
    APP_NAME="$(basename "$APP_FILE")"
fi

echo "Uploading application: $APP_NAME" >&2

RESPONSE="$(
    curl --silent --show-error --fail \
        --connect-timeout 30 \
        --max-time 600 \
        --user "$LT_USERNAME:$LT_ACCESS_KEY" \
        --request POST "$UPLOAD_URL" \
        --form "appFile=@$APP_FILE" \
        --form-string "name=$APP_NAME" \
        --form-string "visibility=individual"
)"

APP_ID="$(
    printf '%s' "$RESPONSE" |
    "$PYTHON_BIN" -c '
import json
import sys

response = json.load(sys.stdin)
app_url = response.get("app_url", "")

if not isinstance(app_url, str) or not app_url.startswith("lt://APP"):
    sys.exit("Invalid application URL in upload response.")

print(app_url)
'
)"

echo "Application uploaded successfully." >&2

printf '%s\n' "$APP_ID"
