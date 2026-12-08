import pytest

from pages.brands_page import BrandsPage
from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.laptop_condition_page import LaptopConditionPage
from pages.laptop_configuration_page import LaptopConfigurationPage
from pages.laptop_product_page import LaptopProductPage
from pages.sell_page import SellPage
from utils.artifact_manager import ArtifactManager
from utils.logger import get_logger
from utils.parameterization import load_test_parameters

pytestmark = [
    pytest.mark.smoke,
    pytest.mark.sanity,
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.e2e,
    pytest.mark.positive,
    pytest.mark.mobile,
    pytest.mark.sell,
    pytest.mark.high,
    pytest.mark.test_case_id(id="TC_003"),
]


logger = get_logger("test_sell_laptop")


@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_003",
        required_fields=[
            "series_name",
            "model_name",
            "laptop_switches_on",
            "screen_size",
            "device_age",
            "original_box",
            "original_charger",
        ],
    ),
)
def test_sell_laptop(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL LAPTOP TEST STARTED ==========")

    # Page Object Initialization

    home_page = HomePage(driver)
    sell_page = SellPage(driver)
    brands_page = BrandsPage(driver)
    laptop_product_page = LaptopProductPage(driver)
    exact_value_page = ExactValuePage(driver)
    configuration_page = LaptopConfigurationPage(driver)
    condition_page = LaptopConditionPage(driver)

    # Test Data

    series_name = dataset["series_name"]
    model_name = dataset["model_name"]

    laptop_switches_on = dataset["laptop_switches_on"]
    screen_size = dataset["screen_size"]

    device_age = dataset["device_age"]

    # 1. Home Page

    home_page.click_sell()

    # 2. Sell Page

    assert sell_page.is_sell_page_displayed(), "Sell Page is not displayed"

    logger.info("Sell Page displayed successfully")

    sell_page.click_sell_laptop()

    # 3. Brands Page

    assert brands_page.is_brands_page_displayed(), "Brands Page is not displayed"

    logger.info("Brands Page displayed successfully")

    brands_page.click_apple()

    # 4. Laptop Series Selection

    assert laptop_product_page.is_product_page_displayed(), "Laptop Product Page is not displayed"

    assert laptop_product_page.is_series_displayed(), "Laptop Series is not displayed"

    logger.info("Laptop Series Page displayed successfully")

    laptop_product_page.select_series(series_name)

    # 5. Laptop Model Selection

    laptop_product_page.select_model(model_name)

    # 6. Exact Value Page

    assert exact_value_page.is_exact_value_page_displayed(), "Exact Value Page is not displayed"

    logger.info("Exact Value Page displayed successfully")

    exact_value_page.click_get_exact_value()

    # 7. Laptop Working Condition

    assert configuration_page.is_switch_on_page_displayed(), (
        "Laptop Switch On Page is not displayed"
    )

    logger.info("Laptop Switch On Page displayed successfully")

    configuration_page.select_switch_on(laptop_switches_on)

    # 8. System Configuration

    assert configuration_page.is_configuration_page_displayed(), (
        "System Configuration Page is not displayed"
    )

    logger.info("System Configuration Page displayed successfully")

    logger.info("Proceeding with default system configuration")

    configuration_page.click_continue()

    # 9. Additional Features

    assert configuration_page.is_additional_features_page_displayed(), (
        "Additional Features Page is not displayed"
    )

    logger.info("Additional Features Page displayed successfully")

    configuration_page.select_screen_size(screen_size)

    configuration_page.click_continue()

    # 10. Device Functionality

    assert configuration_page.is_functionality_page_displayed(), (
        "Device Functionality Page is not displayed"
    )

    logger.info("Device Functionality Page displayed successfully")

    configuration_page.skip_functional_problems()

    # 11. Screen Conditions

    assert condition_page.is_screen_condition_page_displayed(), (
        "Screen Condition Page is not displayed"
    )

    logger.info("Screen Condition Page displayed successfully")

    condition_page.select_screen_conditions()

    condition_page.click_continue()

    # 12. Accessories Page

    assert condition_page.is_accessories_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    condition_page.select_accessories(
        original_box=dataset["original_box"], original_charger=dataset["original_charger"]
    )

    condition_page.click_continue()

    # 13. Device Age Page

    assert condition_page.is_age_page_displayed(), "Device Age Page is not displayed"

    logger.info("Device Age Page displayed successfully")

    condition_page.select_device_age(device_age)

    # 14. Physical Condition Page

    assert condition_page.is_physical_condition_page_displayed(), (
        "Physical Condition Page is not displayed"
    )

    logger.info("Physical Condition Page displayed successfully")

    condition_page.select_physical_conditions()

    condition_page.click_continue()

    # 15. Capture Final Screenshot

    assert ArtifactManager.capture_final_screenshot(driver, "sell_laptop"), (
        "Failed to capture final screenshot"
    )

    logger.info("Final Screenshot captured successfully")

    logger.info("\n========== SELL LAPTOP ACTIONS COMPLETED ==========")
