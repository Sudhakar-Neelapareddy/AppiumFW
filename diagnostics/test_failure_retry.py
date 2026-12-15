"""Explicit-only local diagnostics; intentional failures are expected."""

import pytest
from selenium.common.exceptions import StaleElementReferenceException


@pytest.fixture(autouse=True)
def require_explicit_local_run(request):
    if (
        request.config.getoption("--suite") is not None
        or request.config.appiumfw_provider != "local"
        or request.config.getoption("--parallel") == "true"
        or "diagnostics/test_failure_retry.py" not in request.config.invocation_params.args
    ):
        pytest.skip("Run diagnostics explicitly using the documented local command")


@pytest.mark.test_case_id("FWV001")
def test_assertion_failure(driver):
    raise AssertionError("Intentional diagnostic assertion failure")


@pytest.fixture
def broken_setup(driver):
    raise AssertionError("Intentional diagnostic setup failure")


@pytest.mark.test_case_id("FWV002")
def test_setup_failure(broken_setup):
    raise AssertionError("Diagnostic body must not execute")


@pytest.mark.test_case_id("FWV003")
def test_transient_recovery(request, driver):
    if request.node.attempt_number == 1:
        raise StaleElementReferenceException("Intentional transient diagnostic failure")
    assert request.node.attempt_number == 2


@pytest.mark.test_case_id("FWV005")
def test_retry_exhaustion(driver):
    raise StaleElementReferenceException("Intentional persistent diagnostic failure")
