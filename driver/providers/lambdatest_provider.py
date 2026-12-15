from urllib.parse import quote, urlsplit

from appium import webdriver
from appium.webdriver.client_config import AppiumClientConfig

from config.config_reader import config
from driver.cloud_capabilities import get_cloud_capabilities
from driver.providers.base_provider import BaseDriverProvider
from utils.cloud_config_manager import CloudConfigManager
from utils.cloud_session_manager import CloudSessionManager
from utils.logger import get_logger

logger = get_logger("LambdaTestDriverProvider")


class LambdaTestDriverProvider(BaseDriverProvider):
    def create_driver(
        self,
        *,
        device_id=None,
        ports=None,
        worker_id="master",
        test_name=None,
    ):
        driver = None

        try:
            if device_id or ports:
                raise ValueError("Local device IDs and ports must not be supplied to LambdaTest.")

            if config.get_boolean("parallel", "enabled"):
                raise RuntimeError("Cloud parallel execution is not enabled yet.")

            cloud_config = CloudConfigManager.validate_configuration()

            username, access_key = CloudConfigManager.get_credentials()

            hub_url = cloud_config["hub_url"]

            parsed_url = urlsplit(hub_url)

            if (
                parsed_url.scheme != "https"
                or parsed_url.hostname != "mobile-hub.lambdatest.com"
                or parsed_url.username
                or parsed_url.password
            ):
                raise ValueError("Invalid LambdaTest hub URL.")

            options = get_cloud_capabilities(test_name=test_name)

            client_config = AppiumClientConfig(
                remote_server_addr=hub_url,
                username=username,
                password=access_key,
                timeout=600,
            )

            logger.info(
                "Initializing LambdaTest session | Worker: %s",
                worker_id,
            )

            logger.info(
                "Cloud device: %s",
                cloud_config["device_name"],
            )

            logger.info(
                "Android version: %s",
                cloud_config["platform_version"],
            )

            driver = webdriver.Remote(
                command_executor=hub_url,
                options=options,
                client_config=client_config,
            )

            driver.implicitly_wait(config.get_int("timeouts", "implicit_wait"))

            logger.info(
                "Cloud session created | Session ID: %s",
                driver.session_id,
            )
            driver.cloud_session_manager = CloudSessionManager(
                driver=driver,
                test_name=test_name,
                worker_id=worker_id,
            )
            return driver

        except Exception as exc:
            error_message = str(getattr(exc, "msg", None) or exc)

            try:
                username, access_key = CloudConfigManager.get_credentials()

                for secret in (username, access_key):
                    if secret:
                        error_message = error_message.replace(secret, "[REDACTED]")

                        error_message = error_message.replace(quote(secret, safe=""), "[REDACTED]")

            except Exception:
                error_message = "Error details withheld for security."

            logger.error(
                "LambdaTest initialization failed | Error: %s | Details: %s",
                type(exc).__name__,
                error_message[:1500],
            )

            if driver is not None:
                try:
                    driver.quit()

                except Exception:
                    logger.error("LambdaTest session cleanup failed")

            raise RuntimeError("LambdaTest driver initialization failed.") from None
