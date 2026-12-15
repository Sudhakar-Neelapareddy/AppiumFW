import subprocess

from utils.logger import get_logger

logger = get_logger("DeviceManager")


def execute_adb_command(arguments, timeout=30):
    """Execute an ADB command with centralized error handling."""

    command = ["adb", *arguments]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=timeout,
        )

        return result.stdout.strip()

    except FileNotFoundError as error:
        raise RuntimeError("ADB is not installed or unavailable in PATH") from error

    except subprocess.TimeoutExpired as error:
        raise RuntimeError("ADB command execution timed out") from error

    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"ADB command failed: {error.stderr}") from error


def get_all_devices():
    """Retrieve Android devices and their ADB status."""

    output = execute_adb_command(["devices", "-l"])

    devices = []

    for line in output.splitlines():
        line = line.strip()

        if not line or line.startswith(("List of devices", "*")):
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        device_id = parts[0]
        status = parts[1]

        details = {}

        for part in parts[2:]:
            if ":" in part:
                key, value = part.split(":", 1)
                details[key] = value

        devices.append(
            {
                "device_id": device_id,
                "status": status,
                "model": details.get("model", "Unknown"),
                "product": details.get("product", "Unknown"),
                "device_type": (
                    "Emulator" if device_id.startswith("emulator-") else "Physical Device"
                ),
            }
        )

    logger.info(
        "Total Android devices detected: %s",
        len(devices),
    )

    return devices


def get_connected_devices():
    """Return only online and authorized Android device IDs."""

    devices = [device["device_id"] for device in get_all_devices() if device["status"] == "device"]

    logger.info(
        "Available Android devices: %s",
        devices,
    )

    return devices


def get_device_model(device_id):
    """Retrieve Android device model."""

    return execute_adb_command(
        [
            "-s",
            device_id,
            "shell",
            "getprop",
            "ro.product.model",
        ]
    )


def get_android_version(device_id):
    """Retrieve Android operating system version."""

    return execute_adb_command(
        [
            "-s",
            device_id,
            "shell",
            "getprop",
            "ro.build.version.release",
        ]
    )


def get_device_status(device_id):
    """Retrieve the current ADB status of a device."""

    for device in get_all_devices():
        if device["device_id"] == device_id:
            return device["status"]

    return "not_connected"


def is_device_available(device_id):
    """Check whether a device is eligible for execution."""

    return get_device_status(device_id) == "device"


def get_device_details(device_id):
    """Retrieve detailed information for an available device."""

    if not is_device_available(device_id):
        raise RuntimeError(f"Android device is unavailable: {device_id}")

    return {
        "device_id": device_id,
        "model": get_device_model(device_id),
        "android_version": get_android_version(device_id),
        "status": "device",
        "device_type": ("Emulator" if device_id.startswith("emulator-") else "Physical Device"),
    }


def get_available_device_details():
    """Retrieve detailed information for available devices."""

    return [get_device_details(device_id) for device_id in get_connected_devices()]


def get_available_device_count():
    """Return the number of available Android devices."""

    return len(get_connected_devices())


def resolve_launcher_activity(device_id, app_package):
    """Resolve the enabled launcher component on the assigned Android device."""
    output = execute_adb_command(
        [
            "-s",
            device_id,
            "shell",
            "cmd",
            "package",
            "resolve-activity",
            "--brief",
            "-a",
            "android.intent.action.MAIN",
            "-c",
            "android.intent.category.LAUNCHER",
            app_package,
        ]
    )
    for line in reversed(output.splitlines()):
        package, separator, activity = line.strip().partition("/")
        if (
            separator
            and package == app_package
            and activity
            and not any(c.isspace() for c in activity)
        ):
            return package + activity if activity.startswith(".") else activity
    raise RuntimeError(
        f"No launcher resolved for {app_package} on {device_id}; "
        "configure app_activity explicitly if installing an APK"
    )
