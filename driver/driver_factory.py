import os

from driver.providers.lambdatest_provider import (
    LambdaTestDriverProvider,
)
from driver.providers.local_provider import (
    LocalDriverProvider,
)
from driver.providers.local_provider import (
    build_driver_options as build_local_driver_options,
)
from utils.logger import get_logger

logger = get_logger("DriverFactory")


SUPPORTED_PROVIDERS = {
    "local": LocalDriverProvider,
    "lambdatest": LambdaTestDriverProvider,
}


def get_execution_provider(provider=None):

    provider_name = provider if provider is not None else os.getenv("EXECUTION_PROVIDER", "local")

    provider_name = provider_name.strip().lower()

    if provider_name not in SUPPORTED_PROVIDERS:
        raise ValueError(f"Unsupported execution provider: {provider_name}")

    return provider_name


def get_driver_provider(provider=None):

    provider_name = get_execution_provider(provider)

    provider_class = SUPPORTED_PROVIDERS[provider_name]

    return provider_class()


def build_driver_options(
    *,
    device_id=None,
    ports=None,
):
    return build_local_driver_options(
        device_id=device_id,
        ports=ports,
    )


def create_driver(
    *,
    device_id=None,
    ports=None,
    worker_id="master",
    provider=None,
    test_name=None,
):
    provider_name = get_execution_provider(provider)

    logger.info(
        "Execution provider: %s | Worker: %s",
        provider_name,
        worker_id,
    )

    driver_provider = get_driver_provider(provider_name)

    return driver_provider.create_driver(
        device_id=device_id,
        ports=ports,
        worker_id=worker_id,
        test_name=test_name,
    )
