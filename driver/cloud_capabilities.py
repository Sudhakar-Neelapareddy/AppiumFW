import os

from appium.options.android import UiAutomator2Options

from utils.cloud_config_manager import CloudConfigManager


def get_cloud_capabilities(test_name=None):

    config = CloudConfigManager.validate_configuration()

    options = UiAutomator2Options()

    options.platform_name = config["platform_name"]
    options.automation_name = config["automation_name"]

    options.device_name = config["device_name"]
    options.platform_version = config["platform_version"]
    options.app = config["app_id"]

    cloud_options = {
        "isRealMobile": config["real_device"],
        "build": os.getenv(
            "BUILD_TAG",
            config["build_name"],
        ),
        "name": test_name or "Cloud Infrastructure Validation",
        "project": config["project_name"],
        "timezone": config["timezone"],
        "deviceOrientation": config["device_orientation"],
        "idleTimeout": config["idle_timeout"],
        "queueTimeout": config["queue_timeout"],
        "video": config["video"],
        "visual": config["visual"],
        "console": config["console"],
        "network": config["network"],
        "tunnel": config["tunnel"],
    }

    options.set_capability(
        "lt:options",
        cloud_options,
    )

    return options
