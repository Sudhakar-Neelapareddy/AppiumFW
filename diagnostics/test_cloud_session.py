import pytest


@pytest.mark.framework
@pytest.mark.test_case_id("FWC_001")
def test_cloud_session(driver):
    assert driver.session_id, "Remote session ID is missing"
    assert driver.current_package == "com.lambdatest.proverbial"
    assert driver.page_source.strip(), "Remote UI hierarchy is empty"
