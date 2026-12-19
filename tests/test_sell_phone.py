import pytest

from components.valuation_state import AUTHENTICATION_BLOCKED_REASON, ValuationState
from pages.brands_page import BrandsPage
from pages.device_details_page import DeviceDetailsPage
from pages.exact_value_page import ExactValuePage
from pages.home_page import HomePage
from pages.model_page import ModelPage
from pages.sell_page import SellPage
from pages.valuation_page import ValuationPage
from pages.variant_page import VariantPage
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
    pytest.mark.critical,
]


logger = get_logger("test_sell_phone")


@pytest.mark.smoke
@pytest.mark.sanity
@pytest.mark.test_case_id(id="TC_002")
@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_002",
        required_fields=[
            "model_name",
            "storage_variant",
            "device_answers",
            "esim_type",
            "damages",
            "original_box_available",
            "mobile_age",
        ],
    ),
)
def test_sell_phone(cashify_home, dataset):

    driver = cashify_home

    logger.info("\n========== SELL PHONE TEST STARTED ==========")

    # Page Object Initialization

    home_page = HomePage(driver)
    sell_page = SellPage(driver)
    brands_page = BrandsPage(driver)
    model_page = ModelPage(driver)
    variant_page = VariantPage(driver)
    exact_value_page = ExactValuePage(driver)
    device_details_page = DeviceDetailsPage(driver)

    # Test Data

    model_name = dataset["model_name"]
    storage_variant = dataset["storage_variant"]

    device_answers = dataset["device_answers"]

    esim_type = dataset["esim_type"]
    damages = dataset["damages"]
    original_box_available = dataset["original_box_available"]
    mobile_age = dataset["mobile_age"]

    # 1. Home Page

    home_page.click_sell()

    # 2. Sell Page

    assert sell_page.is_sell_page_displayed(), "Sell Page is not displayed"

    logger.info("Sell Page displayed successfully")

    sell_page.click_sell_phone()

    # 3. Brands Page

    assert brands_page.is_brands_page_displayed(), "Brands Page is not displayed"

    logger.info("Brands Page displayed successfully")

    brands_page.click_apple()

    # 4. Model Page

    model_page.select_model(model_name)

    # 5. Variant Page

    assert variant_page.is_variant_page_displayed(storage_variant), (
        "Expected storage variant is not displayed"
    )

    logger.info("Variant Page displayed successfully")

    variant_page.select_variant(storage_variant)

    # 6. Exact Value Page

    assert exact_value_page.is_exact_value_page_displayed(), "Exact Value Page is not displayed"

    logger.info("Exact Value Page displayed successfully")

    exact_value_page.click_get_exact_value()

    # 7. Device Details Page

    assert device_details_page.is_device_details_page_displayed(), (
        "Device Details Page is not displayed"
    )

    logger.info("Device Details Page displayed successfully")

    device_details_page.complete_device_details(device_answers)

    # 8. eSIM Selection

    device_details_page.select_esim(esim_type)

    device_details_page.click_continue_device_details()

    # Screen/Body Defects Page

    assert device_details_page.is_screen_body_defects_page_displayed(), (
        "Screen/Body Defects Page is not displayed"
    )

    logger.info("Screen/Body Defects Page displayed successfully")

    device_details_page.click_continue_screen_body_defects()
    # 9. Functional or Physical Problems Page

    assert device_details_page.is_damages_page_displayed(), "Device Damages Page is not displayed"

    logger.info("Device Damages Page displayed successfully")

    device_details_page.select_device_damages(damages)

    device_details_page.click_continue_damages()

    # 10. Accessories Page

    assert device_details_page.is_original_box_page_displayed(), "Accessories Page is not displayed"

    logger.info("Accessories Page displayed successfully")

    device_details_page.select_original_box(original_box_available)

    device_details_page.click_continue()

    # 11. Mobile Age Page

    assert device_details_page.is_mobile_age_page_displayed(), "Mobile Age Page is not displayed"

    logger.info("Mobile Age Page displayed successfully")

    device_details_page.select_mobile_age(mobile_age)

    # 12. Capture Final Screen

    assert ArtifactManager.capture_final_screenshot(driver, "sell_phone"), (
        "Failed to capture screenshot"
    )

    logger.info("Screenshot captured successfully")

    logger.info("\n========== SELL PHONE ACTIONS COMPLETED ==========")


@pytest.mark.sanity
@pytest.mark.test_case_id(id="TC_013")
@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_013",
        required_fields=[
            "series_name",
            "model_name",
            "storage_variant",
            "device_answers",
            "mobile_age",
        ],
    ),
)
def test_sell_samsung_phone_with_valid_details(cashify_home, dataset):
    driver = cashify_home
    details = open_samsung_phone_details(driver, dataset)
    details.complete_device_details(dataset["device_answers"])
    details.click_continue_device_details()
    assert details.is_screen_body_defects_page_displayed()
    details.click_continue_screen_body_defects()
    assert details.is_damages_page_displayed()
    details.click_continue_damages()
    assert details.is_original_box_page_displayed()
    details.select_original_box(True)
    details.select_original_s_pen()
    details.click_continue()
    assert details.is_mobile_age_page_displayed()
    details.select_mobile_age(dataset["mobile_age"])
    state = ValuationPage(driver).validate_valuation(
        dataset["model_name"], dataset["storage_variant"]
    )
    if state is ValuationState.AUTHENTICATION_REQUIRED:
        pytest.skip(AUTHENTICATION_BLOCKED_REASON)
    assert ArtifactManager.capture_final_screenshot(driver, "sell_samsung_phone")


def open_samsung_phone_details(cashify_home, dataset):
    driver = cashify_home
    HomePage(driver).click_sell()
    sell = SellPage(driver)
    assert sell.is_sell_page_displayed()
    sell.click_sell_phone()
    brands = BrandsPage(driver)
    assert brands.is_brands_page_displayed()
    brands.click_samsung()
    model = ModelPage(driver)
    model.select_series(dataset["series_name"])
    model.select_series_model(dataset["model_name"])
    variant = VariantPage(driver)
    assert variant.is_variant_page_displayed(dataset["storage_variant"])
    variant.select_variant(dataset["storage_variant"])
    exact = ExactValuePage(driver)
    assert exact.is_exact_value_page_displayed()
    exact.click_get_exact_value()
    details = DeviceDetailsPage(driver)
    assert details.is_device_details_page_displayed()
    return details


@pytest.mark.test_case_id(id="TC_014")
@pytest.mark.parametrize(
    "dataset",
    load_test_parameters(
        "TC_014",
        required_fields=[
            "series_name",
            "model_name",
            "storage_variant",
            "device_answers",
            "screen_body_defects",
            "screen_defects",
            "body_defects",
        ],
    ),
)
def test_sell_phone_with_physical_damage(cashify_home, dataset):
    """Verify valuation for a Samsung phone with screen and body damage."""
    driver = cashify_home
    details = open_samsung_phone_details(driver, dataset)
    details.complete_device_details(dataset["device_answers"])
    details.click_continue_device_details()
    assert details.is_screen_body_defects_page_displayed()
    for option in dataset["screen_body_defects"]:
        details.select_damage_option(option)
    details.click_continue_screen_body_defects()
    details.validate_damage_section("Tell us more about your device screen defects?")
    for option in dataset["screen_defects"]:
        details.select_damage_option(option)
    details.click_continue()
    details.validate_damage_section("Tell us more about your device's body defects?")
    for option in dataset["body_defects"]:
        details.select_damage_option(option)
    details.click_continue()
    assert details.is_damages_page_displayed(), "Functional damage page not displayed"
    details.click_continue_damages()
    assert details.is_original_box_page_displayed()
    details.select_original_box(True)
    details.select_original_s_pen()
    details.click_continue()
    state = ValuationPage(driver).validate_valuation(
        dataset["model_name"], dataset["storage_variant"]
    )
    if state is ValuationState.AUTHENTICATION_REQUIRED:
        pytest.skip(AUTHENTICATION_BLOCKED_REASON)
    assert ArtifactManager.capture_final_screenshot(driver, "sell_phone_with_physical_damage")
