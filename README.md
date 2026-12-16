# AppiumFW

AI-assisted Android automation framework built with Python, Appium, UiAutomator2 and PyTest. Current release: `1.0.0-rc.1` (release candidate, not production-certified).

## Quick start

Use macOS/Linux for host-local resource leases. Install a Python version compatible with the locked dependencies (development environment: Python 3.14), Android SDK/platform-tools, Java, Node.js and Appium with the UiAutomator2 driver. Configure Android SDK and Java paths for your machine. Enable USB debugging on an authorized test device and install the target app.

```bash
bash scripts/setup_framework.sh
source .venv/bin/activate
python scripts/check_release.py
adb devices -l
appium driver list --installed
```

Start Appium in a separate terminal (`appium --address 127.0.0.1 --port 4723`), then check `curl http://127.0.0.1:4723/status`. Keep the device unlocked and use authorized test accounts only.

## Execute tests

```bash
python -m pytest tests/ --app=amazon --suite=smoke --collect-only -q
python -m pytest tests/ --app=amazon --suite=smoke --provider=local --device=YOUR_DEVICE_ID --device-selection=manual --parallel=false
python -m pytest tests/ --app=cashify --suite=smoke --provider=local --device=YOUR_DEVICE_ID --device-selection=manual --parallel=false
```

Replace `YOUR_DEVICE_ID` with an ID from ADB. Cashify, Amazon and Proverbial have existing tests; a profile alone does not establish test coverage. Use `python -m pytest --help` for CLI options. Suite markers select tests; collection is not execution.

## Architecture and operations

See [framework operations guide](docs/framework_operations.md) for architecture, onboarding, parallel execution, cloud, AI, defect management, CI and reporting. Older phase-specific documents are historical and may describe superseded restrictions or output paths.

## Release gates

See [release validation status](docs/release_validation.md). Offline preflight is not a substitute for live regression, security review or CI validation. Never commit credentials, private keys, customer data or runtime evidence. Restrict access to reports and review AI-generated drafts before acting on them.
