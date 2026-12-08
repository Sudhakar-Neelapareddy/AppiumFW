from appium.options.android import UiAutomator2Options


def get_android_capabilities(
    device_name,
    platform_version,
    app_package,
    app_activity,
    *,
    system_port=None,
    mjpeg_port=None,
    chromedriver_port=None,
):

    options = UiAutomator2Options()

    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"

    # Device-specific capabilities

    options.device_name = device_name
    options.udid = device_name
    options.platform_version = platform_version

    # Application capabilities

    options.app_package = app_package
    options.app_activity = app_activity

    # Session configuration

    options.no_reset = True
    options.new_command_timeout = 120

    # Performance optimization

    options.set_capability(
        "appium:disableWindowAnimation",
        True,
    )

    options.set_capability(
        "appium:settings[waitForIdleTimeout]",
        1000,
    )

    options.set_capability(
        "appium:settings[waitForSelectorTimeout]",
        1000,
    )

    # Parallel execution capabilities

    if system_port is not None:
        options.set_capability(
            "appium:systemPort",
            system_port,
        )

    if mjpeg_port is not None:
        options.set_capability(
            "appium:mjpegServerPort",
            mjpeg_port,
        )

    if chromedriver_port is not None:
        options.set_capability(
            "appium:chromedriverPort",
            chromedriver_port,
        )

    return options
