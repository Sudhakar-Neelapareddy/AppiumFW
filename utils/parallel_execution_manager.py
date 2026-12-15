from config.config_reader import config
from utils.logger import get_logger

logger = get_logger("ParallelExecutionManager")


class ParallelExecutionManager:
    @staticmethod
    def is_enabled():

        return config.get_boolean(
            "parallel",
            "enabled",
        )

    @staticmethod
    def get_worker_count():

        workers = config.get_int(
            "parallel",
            "workers",
        )

        if workers < 1:
            raise ValueError("Worker count must be at least 1")

        return workers

    @staticmethod
    def get_device_selection():

        selection = config.get(
            "parallel",
            "device_selection",
        ).lower()

        if selection not in ("manual", "auto"):
            raise ValueError("Device selection must be manual or auto")

        return selection

    @classmethod
    def get_execution_configuration(cls):

        return {
            "enabled": cls.is_enabled(),
            "workers": cls.get_worker_count(),
            "device_selection": cls.get_device_selection(),
            "device_ids": config.get(
                "parallel",
                "device_ids",
            ),
        }

    @classmethod
    def configure_pytest(cls, pytest_config):

        if hasattr(pytest_config, "workerinput"):
            return

        enabled = cls.is_enabled()

        native_workers = getattr(
            pytest_config.option,
            "numprocesses",
            None,
        )

        if native_workers not in (None, 0):
            raise ValueError("Use --parallel=true and --workers instead of the native -n option")

        if getattr(pytest_config.option, "tx", None):
            raise ValueError("Custom xdist execution environments are not supported")

        if not enabled:
            pytest_config.option.numprocesses = 0

            logger.info("Sequential execution configured")

            return

        if not pytest_config.pluginmanager.hasplugin("xdist"):
            raise RuntimeError("pytest-xdist plugin is unavailable")

        workers = cls.get_worker_count()

        cls.get_device_selection()

        # xdist expands -n into tx during CLI parsing, before this hook.
        # Custom framework options must explicitly supply the worker specs.
        pytest_config.option.tx = ["popen"] * workers
        pytest_config.option.numprocesses = workers

        pytest_config.option.dist = "load"

        pytest_config.option.maxworkerrestart = 0

        logger.info(
            "Parallel execution configured | Workers: %s | Distribution: load",
            workers,
        )

        logger.info("Automatic worker restart disabled")
