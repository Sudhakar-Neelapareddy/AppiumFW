import pytest

from pages.amazon.home_page import AmazonHomePage


pytestmark = [
    pytest.mark.mobile,
    pytest.mark.smoke,
    pytest.mark.sanity,
    pytest.mark.regression,
    pytest.mark.functional,
    pytest.mark.positive,
    pytest.mark.home,
    pytest.mark.critical,
]


@pytest.mark.test_case_id(id="AMZ_TC001")
def test_amazon_home_page(prepared_application):

    assert (
        prepared_application.current_package
        == "in.amazon.mShop.android.shopping"
    )

    AmazonHomePage(
        prepared_application
    ).assert_home_page()
