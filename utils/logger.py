import logging
import os
from datetime import datetime
from pathlib import Path

from config.config_reader import config

PROJECT_ROOT = Path(__file__).resolve().parent.parent

LOG_DIRECTORY = PROJECT_ROOT / "logs" / config.get("framework", "application")

LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

RUN_TIMESTAMP = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

WORKER_ID = os.environ.get(
    "PYTEST_XDIST_WORKER",
    "master",
)

DEVICE_ID = config.get("android", "device_name") if WORKER_ID == "master" else "UNASSIGNED"

LOG_FILE = LOG_DIRECTORY / (f"automation_{WORKER_ID}_{RUN_TIMESTAMP}_{os.getpid()}.log")


class WorkerContextFilter(logging.Filter):
    def filter(self, record):

        record.worker_id = WORKER_ID
        record.device_id = DEVICE_ID

        return True


def get_worker_id():

    return WORKER_ID


def get_log_file():

    return LOG_FILE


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

    formatter = logging.Formatter(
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

    file_handler = logging.FileHandler(
        LOG_FILE,
        mode="a",
        encoding="utf-8",
    )

    file_handler.setLevel(log_level)

    file_handler.setFormatter(formatter)

    file_handler.addFilter(context_filter)

    logger.addHandler(console_handler)

    logger.addHandler(file_handler)

    return logger


def configure_log_level():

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

        logger_instance.setLevel(log_level)

        for handler in logger_instance.handlers:
            handler.setLevel(log_level)
