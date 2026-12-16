import os
from configparser import ConfigParser
from pathlib import Path

from config.config_reader import config as framework_config


class CloudConfigManager:
    PROJECT_ROOT = Path(__file__).resolve().parents[1]

    CONFIG_FILE = PROJECT_ROOT / "config" / "providers" / "lambdatest.ini"

    @classmethod
    def load_config(cls):

        if not cls.CONFIG_FILE.is_file():
            raise FileNotFoundError("LambdaTest configuration file not found.")

        parser = ConfigParser()
        parser.read(cls.CONFIG_FILE, encoding="utf-8")

        if not parser.has_section("lambdatest"):
            raise ValueError("Missing LambdaTest configuration section.")

        return parser["lambdatest"]

    @staticmethod
    def get_credentials():

        username = os.getenv("LT_USERNAME", "").strip()
        access_key = os.getenv("LT_ACCESS_KEY", "").strip()

        if not username or not access_key:
            raise ValueError("LambdaTest credentials are not configured.")

        return username, access_key

    @classmethod
    def get_configuration(cls):

        config = cls.load_config()

        return {
            "hub_url": config["hub_url"],
            "platform_name": config["platform_name"],
            "automation_name": config["automation_name"],
            "device_name": os.getenv(
                "LT_DEVICE_NAME",
                config["device_name"],
            ),
            "platform_version": os.getenv(
                "LT_PLATFORM_VERSION",
                config["platform_version"],
            ),
            "app_id": os.getenv(
                "LT_APP_ID",
                framework_config.get("application_assets", "cloud_app_id")
                or (
                    config["app_id"]
                    if framework_config.get("framework", "application") == "proverbial"
                    else ""
                ),
            ),
            "real_device": config.getboolean("real_device"),
            "build_name": config["build_name"],
            "project_name": config["project_name"],
            "video": config.getboolean("video"),
            "visual": config.getboolean("visual"),
            "console": config.getboolean("console"),
            "network": config.getboolean("network"),
            "tunnel": config.getboolean("tunnel"),
            "timezone": config["timezone"],
            "device_orientation": config["device_orientation"],
            "idle_timeout": config.getint("idle_timeout"),
            "queue_timeout": config.getint("queue_timeout"),
        }

    @classmethod
    def validate_configuration(cls):

        cls.get_credentials()

        configuration = cls.get_configuration()

        required_fields = (
            "hub_url",
            "platform_name",
            "automation_name",
            "device_name",
            "platform_version",
            "app_id",
        )

        for field in required_fields:
            if not configuration[field].strip():
                raise ValueError(f"Missing LambdaTest configuration: {field}")

        if not configuration["app_id"].startswith("lt://"):
            raise ValueError("Invalid LambdaTest application ID.")

        return configuration
