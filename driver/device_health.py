"""Bounded reconnect checks; never restart shared ADB or an unknown emulator."""

import time


class DeviceUnavailable(RuntimeError):
    pass


def wait_for_device(device, probe, timeout=15, interval=2):
    deadline = time.monotonic() + timeout
    while True:
        try:
            if device in probe():
                return
        except RuntimeError:
            pass
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise DeviceUnavailable(f"Device unavailable: {device}")
        time.sleep(min(interval, remaining))
