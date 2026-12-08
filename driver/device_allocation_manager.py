from config.config_reader import config
from driver.device_manager import get_connected_devices
from utils.logger import get_logger

logger = get_logger("DeviceAllocationManager")


class DeviceAllocationManager:
    @staticmethod
    def is_parallel_enabled():
        return config.get_boolean("parallel", "enabled")

    @staticmethod
    def get_worker_count():

        workers = config.get_int("parallel", "workers")

        if workers < 1:
            raise ValueError("Worker count must be at least 1")

        return workers

    @staticmethod
    def get_selection_mode():

        mode = (
            config.get(
                "parallel",
                "device_selection",
            )
            .strip()
            .lower()
        )

        if mode not in ("manual", "auto"):
            raise ValueError("Device selection must be manual or auto")

        return mode

    @staticmethod
    def get_configured_devices():

        raw_devices = config.get(
            "parallel",
            "device_ids",
        )

        devices = [device.strip() for device in raw_devices.split(",") if device.strip()]

        if len(devices) != len(set(devices)):
            raise ValueError("Duplicate device IDs found in configuration")

        return devices

    @classmethod
    def get_selected_devices(cls):

        available_devices = get_connected_devices()

        if not available_devices:
            raise RuntimeError("No available Android devices detected")

        if not cls.is_parallel_enabled():
            device_id = config.get(
                "android",
                "device_name",
            ).strip()

            if device_id not in available_devices:
                raise RuntimeError(f"Configured device unavailable: {device_id}")

            return [device_id]

        mode = cls.get_selection_mode()
        workers = cls.get_worker_count()

        if mode == "manual":
            selected_devices = cls.get_configured_devices()

            if not selected_devices:
                raise ValueError("No device IDs configured for manual selection")

            unavailable_devices = [
                device for device in selected_devices if device not in available_devices
            ]

            if unavailable_devices:
                raise RuntimeError(f"Configured devices unavailable: {unavailable_devices}")

        else:
            selected_devices = sorted(available_devices)

        if len(selected_devices) < workers:
            raise RuntimeError(
                f"Insufficient Android devices. "
                f"Required: {workers}, "
                f"Available: {len(selected_devices)}"
            )

        return selected_devices[:workers]

    @classmethod
    def create_worker_assignments(cls):

        devices = cls.get_selected_devices()

        if not cls.is_parallel_enabled():
            assignments = {
                "master": devices[0],
            }

        else:
            assignments = {f"gw{index}": device_id for index, device_id in enumerate(devices)}

        logger.info(
            "Device assignments prepared: %s",
            assignments,
        )

        return assignments

    @staticmethod
    def get_assigned_device(worker_id, assignments):

        if worker_id not in assignments:
            raise RuntimeError(f"No device assigned to worker: {worker_id}")

        return assignments[worker_id]

    @classmethod
    def get_allocation_configuration(cls):

        return {
            "parallel_enabled": cls.is_parallel_enabled(),
            "workers": cls.get_worker_count(),
            "selection_mode": cls.get_selection_mode(),
            "configured_devices": cls.get_configured_devices(),
        }
