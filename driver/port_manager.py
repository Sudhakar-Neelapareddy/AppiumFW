import socket

from config.config_reader import config
from utils.logger import get_logger

logger = get_logger("PortManager")


class PortManager:
    @staticmethod
    def validate_port(port):

        if not isinstance(port, int) or not 1024 <= port <= 65535:
            raise ValueError(f"Invalid port number: {port}")

        return port

    @classmethod
    def is_port_available(cls, port):

        cls.validate_port(port)

        with socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM,
        ) as connection:
            try:
                connection.bind(("127.0.0.1", port))
                return True

            except OSError:
                return False

    @staticmethod
    def get_base_ports():

        return {
            "system_port": config.get_int("parallel", "system_port_start"),
            "mjpeg_port": config.get_int("parallel", "mjpeg_port_start"),
            "chromedriver_port": config.get_int("parallel", "chromedriver_port_start"),
        }

    @classmethod
    def get_worker_ports(cls, worker_index):

        if not isinstance(worker_index, int) or worker_index < 0:
            raise ValueError(f"Invalid worker index: {worker_index}")

        base_ports = cls.get_base_ports()

        return {
            name: cls.validate_port(base_port + worker_index)
            for name, base_port in base_ports.items()
        }

    @classmethod
    def validate_port_assignments(
        cls,
        assignments,
        check_availability=True,
    ):

        allocated_ports = {}

        for worker_id, ports in assignments.items():
            for port_name, port in ports.items():
                cls.validate_port(port)

                if port in allocated_ports:
                    raise RuntimeError(
                        f"Duplicate port allocation: {port}. "
                        f"Already assigned to "
                        f"{allocated_ports[port]}"
                    )

                if check_availability and not cls.is_port_available(port):
                    raise RuntimeError(
                        f"Port unavailable: {port} | Worker: {worker_id} | Type: {port_name}"
                    )

                allocated_ports[port] = f"{worker_id}:{port_name}"

        logger.info("Port assignments validated successfully")

        return True

    @classmethod
    def create_port_assignments(
        cls,
        worker_count,
        check_availability=True,
    ):

        if not isinstance(worker_count, int) or worker_count < 1:
            raise ValueError("Worker count must be at least 1")

        assignments = {f"gw{index}": cls.get_worker_ports(index) for index in range(worker_count)}

        cls.validate_port_assignments(
            assignments,
            check_availability=check_availability,
        )

        logger.info(
            "Worker port assignments: %s",
            assignments,
        )

        return assignments
