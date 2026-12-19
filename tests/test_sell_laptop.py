import pytest

from components.valuation_state import AUTHENTICATION_BLOCKED_REASON, ValuationState
from pages.brands_page import BrandsPage
from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.laptop_condition_page import LaptopConditionPage
from pages.laptop_configuration_page import LaptopConfigurationPage
from pages.laptop_product_page import LaptopProductPage
from pages.sell_page import SellPage
from pages.valuation_page import ValuationPage
from utils.artifact_manager import ArtifactManager
from utils.logger import get_logger
from utils.parameterization import load_test_parameters

pytestmark = [
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.e2e,
    pytest.mark.positive,
    pytest.mark.mobile,
    pytest.mark.sell,
    pytest.mark.high,
]


logger = get_logger("test_sell_laptop")


@pytest.mark.smoke
@pytest.mark.sanity
@pytest.mark.test_case_id(id="TC_003")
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


@pytest.mark.test_case_id(id="TC_022")
@pytest.mark.parametrize(
    "dataset",
    load_test_parameters("TC_022", required_fields=["model_name", "laptop_switches_on"]),
)
def test_sell_laptop_not_switching_on(cashify_home, dataset):
    driver = cashify_home
    HomePage(driver).click_sell()
    sell = SellPage(driver)
    assert sell.is_sell_page_displayed()
    sell.click_sell_laptop()
    brands = BrandsPage(driver)
    assert brands.is_brands_page_displayed()
    brands.click_samsung()
    product = LaptopProductPage(driver)
    assert product.is_product_page_displayed()
    product.select_model(dataset["model_name"])
    exact = ExactValuePage(driver)
    assert exact.is_exact_value_page_displayed()
    exact.click_get_exact_value()
    configuration = LaptopConfigurationPage(driver)
    assert configuration.is_switch_on_page_displayed()
    configuration.select_switch_on(dataset["laptop_switches_on"])
    assert configuration.is_configuration_page_displayed()
    configuration.click_continue()
    state = ValuationPage(driver).validate_valuation(dataset["model_name"])
    if state is ValuationState.AUTHENTICATION_REQUIRED:
        pytest.skip(AUTHENTICATION_BLOCKED_REASON)
    assert ArtifactManager.capture_final_screenshot(driver, "sell_laptop_not_switching_on")


@pytest.mark.test_case_id(id="TC_023")
@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_023",
        required_fields=[
            "model_name",
            "laptop_switches_on",
            "screen_size",
            "graphics_card",
            "original_box",
            "original_charger",
            "device_age",
        ],
    ),
)
def test_sell_laptop_without_accessories(cashify_home, dataset):
    driver = cashify_home
    HomePage(driver).click_sell()
    sell = SellPage(driver)
    assert sell.is_sell_page_displayed(), "Sell page not displayed"
    sell.click_sell_laptop()
    brands = BrandsPage(driver)
    assert brands.is_brands_page_displayed(), "Brands page not displayed"
    brands.click_samsung()
    product = LaptopProductPage(driver)
    assert product.is_product_page_displayed(), "Laptop product page not displayed"
    product.select_model(dataset["model_name"])
    exact = ExactValuePage(driver)
    assert exact.is_exact_value_page_displayed(), "Exact value page not displayed"
    exact.click_get_exact_value()
    configuration = LaptopConfigurationPage(driver)
    condition = LaptopConditionPage(driver)
    assert configuration.is_switch_on_page_displayed(), "Switch-on question not displayed"
    configuration.select_switch_on(dataset["laptop_switches_on"])
    assert configuration.is_configuration_page_displayed(), "Configuration not displayed"
    configuration.click_continue()
    assert configuration.is_additional_features_page_displayed(), (
        "Additional features not displayed"
    )
    configuration.select_screen_size(dataset["screen_size"])
    configuration.select_graphics_card(dataset["graphics_card"])
    configuration.click_continue()
    assert configuration.is_functionality_page_displayed(), "Functionality page not displayed"
    configuration.skip_functional_problems()
    assert condition.is_screen_condition_page_displayed(), "Screen condition not displayed"
    condition.select_screen_conditions()
    condition.click_continue()
    assert condition.is_accessories_page_displayed(), "Accessories page not displayed"
    assert dataset["original_box"] is False and dataset["original_charger"] is False
    condition.select_accessories(
        original_box=dataset["original_box"], original_charger=dataset["original_charger"]
    )
    condition.click_continue()
    assert condition.is_age_page_displayed(), "Age page not displayed"
    condition.select_device_age(dataset["device_age"])
    assert condition.is_physical_condition_page_displayed(), "Physical condition not displayed"
    condition.select_physical_conditions()
    condition.click_continue()
    state = ValuationPage(driver).validate_valuation(dataset["model_name"])
    if state is ValuationState.AUTHENTICATION_REQUIRED:
        pytest.skip(AUTHENTICATION_BLOCKED_REASON)
    assert ArtifactManager.capture_final_screenshot(driver, "sell_laptop_without_accessories")
