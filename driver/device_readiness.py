"""Conservative Android readiness checks; never bypass a device lock."""

from driver.device_health import DeviceUnavailable


def ensure_device_ready(driver):
    if driver.is_locked():
        raise DeviceUnavailable("Android device is locked; unlock it manually and retry")
    if driver.current_package == "com.android.systemui":
        # Back dismisses the notification shade without granting permissions.
        driver.back()
        if driver.current_package == "com.android.systemui":
            raise DeviceUnavailable("Android system overlay remains active; dismiss it manually")
