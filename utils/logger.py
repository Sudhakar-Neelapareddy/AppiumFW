import logging
import os
from datetime import datetime
from pathlib import Path

from config.config_reader import config
from utils.run_context import evidence_path
from utils.secret_masking import RedactingFormatter

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RUN_TIMESTAMP = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

WORKER_ID = os.environ.get(
    "PYTEST_XDIST_WORKER",
    "master",
)

DEVICE_ID = config.get("android", "device_name") if WORKER_ID == "master" else "UNASSIGNED"

_file_logging_enabled = False


class WorkerContextFilter(logging.Filter):
    def filter(self, record):

        record.worker_id = WORKER_ID
        record.device_id = DEVICE_ID

        return True


def get_worker_id():

    return WORKER_ID


def get_log_file():

    directory = evidence_path(
        config, PROJECT_ROOT / "logs" / config.get("framework", "application")
    )
    return directory / f"automation_{WORKER_ID}_{RUN_TIMESTAMP}_{os.getpid()}.log"


def configure_worker_context(device_id):

    global DEVICE_ID

    DEVICE_ID = str(device_id)


def get_logger(name):

    logger = logging.getLogger(f"AppiumFW.{name}")

    log_level = config.get(
        "framework",
        "log_level",
    ).upper()

    logger.setLevel(log_level)

    logger.propagate = False

    if logger.handlers:
        return logger

    formatter = RedactingFormatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)-8s | "
            "Worker: %(worker_id)s | "
            "Device: %(device_id)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    context_filter = WorkerContextFilter()

    console_handler = logging.StreamHandler()

    console_handler.setLevel(log_level)

    console_handler.setFormatter(formatter)

    console_handler.addFilter(context_filter)

    logger.addHandler(console_handler)
    if _file_logging_enabled:
        _configure_file_handler(logger, log_level)

    return logger


def _configure_file_handler(logger, log_level):
    path = get_log_file()
    for handler in list(logger.handlers):
        if isinstance(handler, logging.FileHandler):
            if Path(handler.baseFilename) == path:
                return
            logger.removeHandler(handler)
            handler.close()
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(path, mode="a", encoding="utf-8")
    handler.setLevel(log_level)
    handler.setFormatter(logger.handlers[0].formatter)
    handler.addFilter(WorkerContextFilter())
    logger.addHandler(handler)


def configure_log_level():
    global _file_logging_enabled
    _file_logging_enabled = True

    log_level = config.get(
        "framework",
        "log_level",
    ).upper()

    for name, logger_instance in logging.Logger.manager.loggerDict.items():
        if not name.startswith("AppiumFW."):
            continue

        if not isinstance(
            logger_instance,
            logging.Logger,
        ):
            continue

        _configure_file_handler(logger_instance, log_level)
        logger_instance.setLevel(log_level)

        for handler in logger_instance.handlers:
            handler.setLevel(log_level)
