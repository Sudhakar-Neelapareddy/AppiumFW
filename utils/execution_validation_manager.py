from config.config_reader import config
from driver.device_allocation_manager import (
    DeviceAllocationManager,
)
from driver.device_manager import get_device_details
from driver.port_manager import PortManager
from utils.logger import get_logger

logger = get_logger("ExecutionValidationManager")


class ExecutionValidationManager:
    @classmethod
    def validate_execution(cls, reserve_ports=True):

        logger.info("Starting pre-execution validation")

        parallel_enabled = config.get_boolean(
            "parallel",
            "enabled",
        )

        worker_assignments = DeviceAllocationManager.create_worker_assignments()

        cls.validate_device_assignments(worker_assignments)

        device_details = {}

        for worker_id, device_id in worker_assignments.items():
            device_details[worker_id] = get_device_details(device_id)

        port_assignments = {}

        if parallel_enabled and reserve_ports:
            port_assignments = PortManager.create_port_assignments(
                worker_count=len(worker_assignments),
                check_availability=True,
            )

            cls.validate_worker_mapping(
                worker_assignments,
                port_assignments,
            )

        execution_plan = {
            "parallel_enabled": parallel_enabled,
            "worker_count": len(worker_assignments),
            "device_assignments": worker_assignments,
            "port_assignments": port_assignments,
            "device_details": device_details,
        }

        cls.log_execution_plan(execution_plan)

        logger.info("Pre-execution validation completed")

        return execution_plan

    @staticmethod
    def validate_device_assignments(assignments):

        if not assignments:
            raise RuntimeError("No device assignments available")

        device_ids = list(assignments.values())

        if len(device_ids) != len(set(device_ids)):
            raise RuntimeError("Duplicate device assignments detected")

        logger.info(
            "Device assignments validated | Devices: %s",
            len(device_ids),
        )

    @staticmethod
    def validate_worker_mapping(
        device_assignments,
        port_assignments,
    ):

        if set(device_assignments) != set(port_assignments):
            raise RuntimeError("Device and port worker assignments do not match")

        logger.info("Worker device and port mapping validated")

    @staticmethod
    def log_execution_plan(execution_plan):

        logger.info(
            "Execution mode: %s",
            "Parallel" if execution_plan["parallel_enabled"] else "Sequential",
        )

        logger.info(
            "Total workers: %s",
            execution_plan["worker_count"],
        )

        for worker_id, device_id in execution_plan["device_assignments"].items():
            details = execution_plan["device_details"][worker_id]

            ports = execution_plan["port_assignments"].get(worker_id, {})

            logger.info(
                "Worker: %s | Device: %s | Model: %s | Android: %s | Ports: %s",
                worker_id,
                device_id,
                details["model"],
                details["android_version"],
                ports,
            )
