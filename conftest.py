import json
from html import escape

import pytest
from pytest_metadata.plugin import metadata_key
from selenium.common.exceptions import InvalidSessionIdException, WebDriverException

from config.config_reader import config
from config.config_reader import config as framework_config
from driver.device_health import wait_for_device
from driver.device_manager import get_connected_devices
from driver.driver_factory import create_driver, get_execution_provider
from driver.infrastructure_failure import infrastructure_reason
from driver.port_manager import PortManager
from driver.resource_lease import ResourceLease
from utils.allure_classification_manager import AllureClassificationManager
from utils.allure_report_manager import AllureReportManager
from utils.application_manager import ApplicationManager
from utils.application_selection import matches_application
from utils.artifact_manager import ArtifactManager
from utils.cli_manager import CLIManager
from utils.cloud_config_manager import CloudConfigManager
from utils.config_validator import ConfigValidator
from utils.excel_report_manager import ExcelReportManager
from utils.execution_validation_manager import (
    ExecutionValidationManager,
)
from utils.html_report_manager import HTMLReportManager
from utils.json_report_manager import JSONReportManager
from utils.logger import (
    configure_log_level,
    configure_worker_context,
    get_logger,
    get_worker_id,
)
from utils.parallel_execution_manager import (
    ParallelExecutionManager,
)
from utils.recording_manager import RecordingManager
from utils.retry_manager import RetryManager
from utils.run_context import configure_run, new_run_id
from utils.suite_manager import matches_suite
from utils.test_data_manager import TestDataManager

logger = get_logger("PytestExecution")

excel_report_manager = None


# ============================================================
# DRIVER FIXTURE
# ============================================================


@pytest.fixture(scope="function")
def driver(request):

    logger.info("Starting Appium session")

    try:
        assignment = request.config.appiumfw_assignment

        if request.config.appiumfw_provider == "local":
            # Sequential runs acquire lazily so offline diagnostics remain usable.
            if not assignment["ports"]:
                lease = ResourceLease()
                request.config.add_cleanup(lease.close)
                assignment["ports"] = lease.reserve(
                    {"master": assignment["device_id"]},
                    PortManager.get_base_ports(),
                    PortManager.is_port_available,
                )["master"]
            wait_for_device(assignment["device_id"], get_connected_devices)

        appium_driver = create_driver(
            device_id=assignment["device_id"]
            if request.config.appiumfw_provider == "local"
            else None,
            ports=assignment["ports"],
            provider=request.config.appiumfw_provider,
            test_name=request.node.nodeid,
            worker_id=get_worker_id(),
        )

    except Exception:
        logger.exception("Appium driver initialization failed")
        raise

    appium_driver.appiumfw_provider = request.config.appiumfw_provider
    request.node.active_appium_driver = appium_driver
    request.addfinalizer(lambda: setattr(request.node, "active_appium_driver", None))
    cloud_session = getattr(appium_driver, "cloud_session_manager", None)
    recording_manager = None

    try:
        try:
            if cloud_session is None:
                recording_manager = RecordingManager(
                    driver=appium_driver,
                    test_name=(f"attempt_{request.node.attempt_number}_{request.node.nodeid}"),
                )

                recording_manager.start_recording()

        except Exception:
            logger.exception("Screen recording initialization failed")

        yield appium_driver

    finally:
        if recording_manager is not None:
            try:
                setup_report = getattr(
                    request.node,
                    "rep_setup",
                    None,
                )

                call_report = getattr(
                    request.node,
                    "rep_call",
                    None,
                )

                failed = any(
                    report is not None and report.failed
                    for report in (
                        setup_report,
                        call_report,
                    )
                )

                passed = (
                    setup_report is not None
                    and setup_report.passed
                    and call_report is not None
                    and call_report.passed
                )

                if not failed and not passed:
                    recording_manager.retain = "none"

                recording_path = recording_manager.stop_recording(
                    failed=failed,
                )

                if recording_path is not None:
                    request.node.recording_path = str(recording_path)

                    logger.info(
                        "Test recording saved: %s",
                        recording_path,
                    )

            except Exception:
                logger.exception("Screen recording cleanup failed")

        if cloud_session is not None:
            setup = getattr(request.node, "rep_setup", None)
            call = getattr(request.node, "rep_call", None)
            try:
                if any(r is not None and r.failed for r in (setup, call)):
                    cloud_session.update_status("failed")
                elif setup is not None and setup.passed and call is not None and call.passed:
                    cloud_session.update_status("passed")
            finally:
                closed = cloud_session.close_session()
                request.node.cloud_session_details = cloud_session.get_session_details()
                if not closed:
                    raise RuntimeError("Cloud session cleanup failed")
        else:
            logger.info("Closing Appium session")

            try:
                appium_driver.quit()

                logger.info("Appium session closed successfully")

            except InvalidSessionIdException:
                logger.warning("Appium session was already terminated")

            except Exception:
                logger.exception("Failed to close Appium session")
                raise


# ============================================================
# CASHIFY HOME FIXTURE
# ============================================================


@pytest.fixture(scope="function")
def prepared_application(driver):

    logger.info("Preparing application")

    app_manager = ApplicationManager(driver)

    restart_before_test = config.get_boolean(
        "lifecycle",
        "restart_before_test",
    )

    if restart_before_test:
        logger.info("Restarting application before business test")

        app_manager.restart_app()

    else:
        logger.info("Application restart disabled in configuration")

        app_manager.bring_to_foreground()

    return driver


@pytest.fixture(scope="function")
def cashify_home(prepared_application):
    from components.home_recovery import HomeRecovery

    driver = prepared_application
    home_recovery = HomeRecovery(driver)

    home_recovery.recover_home()

    logger.info("Cashify HomePage is ready for test execution")

    return driver


# ============================================================
# TEST DATA MANAGER FIXTURE
# ============================================================


@pytest.fixture(scope="session")
def test_data_manager():

    logger.info("Initializing Test Data Manager")

    manager = TestDataManager()

    logger.info(
        "Test Data Manager initialized | Source: %s",
        manager.get_data_source(),
    )

    return manager


# ============================================================
# TEST DATA FIXTURE
# ============================================================


@pytest.fixture(scope="function")
def test_data(test_data_manager):

    def load_data(
        test_case_id,
        required_fields=None,
    ):

        return test_data_manager.get_test_data(
            test_case_id=test_case_id,
            required_fields=required_fields,
        )

    return load_data


# ============================================================
# CUSTOM CLI ARGUMENTS
# ============================================================


def pytest_addoption(parser):

    CLIManager.register_options(parser)


# ============================================================
# RUNTIME CONFIGURATION HOOK
# ============================================================


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):

    try:
        overrides = CLIManager.get_overrides(config)

        framework_config.apply_overrides(overrides)

        provider = get_execution_provider(config.getoption("--provider"))
        config.appiumfw_provider = provider
        if config.option.collectonly:
            # Discovery must not initialize runtime reporters or cloud sessions.
            config.option.htmlpath = None
            config.option.allure_report_dir = None
            config.option.clean_alluredir = False
            config.option.xmlpath = None
            config.option.numprocesses = 0
            config.option.tx = []
            return
        if provider == "lambdatest":
            if framework_config.get_boolean("parallel", "enabled"):
                raise ValueError("Cloud parallel execution is not enabled yet")
            if any(
                config.getoption(option) is not None
                for option in (
                    "--device",
                    "--device-ids",
                    "--appium-url",
                    "--platform-version",
                    "--device-selection",
                )
            ):
                raise ValueError("Use LT_* configuration for cloud devices")
            cloud = CloudConfigManager.validate_configuration()
        ConfigValidator.validate(provider=provider)

        run_id = (
            config.workerinput["appiumfw_run_id"]
            if hasattr(config, "workerinput")
            else new_run_id()
        )
        config.appiumfw_run_id = run_id
        configure_run(framework_config, run_id)
        configure_log_level()

        ParallelExecutionManager.configure_pytest(config)

        if provider == "lambdatest":
            config.appiumfw_assignment = {"device_id": cloud["device_name"], "ports": {}}
            configure_worker_context(cloud["device_name"])
        elif hasattr(config, "workerinput"):
            assignment = config.workerinput["appiumfw_assignment"]

            config.appiumfw_assignment = assignment

            configure_worker_context(assignment["device_id"])

        elif framework_config.get_boolean("parallel", "enabled"):
            config.appiumfw_execution_plan = ExecutionValidationManager.validate_execution(
                reserve_ports=False
            )
            lease = ResourceLease()
            config.add_cleanup(lease.close)
            plan = config.appiumfw_execution_plan
            plan["port_assignments"] = lease.reserve(
                plan["device_assignments"],
                PortManager.get_base_ports(),
                PortManager.is_port_available,
            )

            configure_worker_context("CONTROLLER")

        else:
            config.appiumfw_assignment = {
                "device_id": framework_config.get(
                    "android",
                    "device_name",
                ),
                "ports": {},
            }

            configure_worker_context(config.appiumfw_assignment["device_id"])

        RetryManager.configure_pytest(config)

        HTMLReportManager.configure_pytest(config)
        AllureReportManager.configure_pytest(config)
        metadata = config.stash.setdefault(
            metadata_key,
            {},
        )

        pytest_metadata(metadata)
        metadata.update(provider_metadata(provider))
        metadata["Test Suite"] = config.getoption("--suite") or "custom"

        logger.info("Runtime configuration initialized successfully")

        for (section, key), value in overrides.items():
            logger.info(
                "CLI override applied | [%s] %s = %s",
                section,
                key,
                value,
            )

    except Exception as error:
        raise pytest.UsageError(f"Framework configuration failed: {error}") from error


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):

    execution_plan = node.config.appiumfw_execution_plan

    worker_id = node.gateway.id

    device_id = execution_plan["device_assignments"][worker_id]

    ports = execution_plan["port_assignments"][worker_id]

    node.workerinput["appiumfw_run_id"] = node.config.appiumfw_run_id
    node.workerinput["appiumfw_assignment"] = {
        "device_id": device_id,
        "ports": ports,
    }

    logger.info(
        "Worker configured | Worker: %s | Device: %s | Ports: %s",
        worker_id,
        device_id,
        ports,
    )


# ============================================================
# HTML REPORT TITLE
# ============================================================


@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):

    report.title = HTMLReportManager.get_report_title()


# ============================================================
# EXECUTION ENVIRONMENT METADATA
# ============================================================


def provider_metadata(provider):
    values = {"Execution Provider": provider}
    if provider == "lambdatest":
        cloud = CloudConfigManager.get_configuration()
        values.update(
            {
                "Application": cloud["app_id"],
                "Device": cloud["device_name"],
                "Platform": cloud["platform_name"],
                "Android Version": cloud["platform_version"],
                "Appium Server": "LambdaTest cloud hub",
            }
        )
    return values


@pytest.hookimpl(optionalhook=True)
def pytest_metadata(metadata):

    metadata.update(
        {
            "Framework": "AppiumFW",
            "Application": framework_config.get("framework", "application").capitalize(),
            "Environment": config.get(
                "framework",
                "environment",
            ).upper(),
            "Device": config.get(
                "android",
                "device_name",
            ),
            "Platform": config.get(
                "android",
                "platform_name",
            ),
            "Android Version": config.get(
                "android",
                "platform_version",
            ),
            "Appium Server": config.get(
                "appium",
                "server_url",
            ),
            "Test Data Source": config.get(
                "test_data",
                "source",
            ),
            "Retry Enabled": config.get(
                "retry",
                "enabled",
            ),
        }
    )


# ============================================================
# CUSTOM HTML REPORT TABLE HEADER
# ============================================================


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):

    cells.insert(
        1,
        "<th>Test Case ID</th>",
    )

    cells.insert(
        3,
        "<th>Attempt</th>",
    )

    cells.insert(
        4,
        "<th>Worker</th>",
    )

    cells.insert(
        5,
        "<th>Device</th>",
    )


# ============================================================
# CUSTOM HTML REPORT TABLE ROW
# ============================================================


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):

    test_case_id = escape(
        str(
            getattr(
                report,
                "test_case_id",
                "UNMAPPED",
            )
        )
    )

    attempt = escape(
        str(
            getattr(
                report,
                "attempt_number",
                1,
            )
        )
    )

    worker_id = escape(
        str(
            getattr(
                report,
                "worker_id",
                "UNKNOWN",
            )
        )
    )

    device_id = escape(
        str(
            getattr(
                report,
                "device_id",
                "UNASSIGNED",
            )
        )
    )

    cells.insert(
        1,
        f"<td>{test_case_id}</td>",
    )

    cells.insert(
        3,
        f"<td>{attempt}</td>",
    )

    cells.insert(
        4,
        f"<td>{worker_id}</td>",
    )

    cells.insert(
        5,
        f"<td>{device_id}</td>",
    )


# ============================================================
# PYTEST SESSION START HOOK
# ============================================================


def pytest_sessionstart(session):

    global excel_report_manager

    if session.config.option.collectonly:
        excel_report_manager = None
        return

    logger.info("=" * 70)

    logger.info("AUTOMATION TEST SESSION STARTED")

    logger.info(
        "Project root: %s",
        session.config.rootpath,
    )

    # Initialize Excel Report Manager

    try:
        excel_report_manager = ExcelReportManager(
            collection_only=hasattr(
                session.config,
                "workerinput",
            ),
        )

    except Exception:
        excel_report_manager = None

        logger.exception("Excel report initialization failed")

    # Generate Allure environment properties

    try:
        AllureReportManager.generate_environment_properties(
            provider=session.config.appiumfw_provider,
            suite=session.config.getoption("--suite") or "custom",
        )

    except Exception:
        logger.exception("Allure environment properties generation failed")

    logger.info("=" * 70)


# ============================================================
# PYTEST COLLECTION HOOK
# ============================================================


def pytest_collection_modifyitems(config, items):
    suite = config.getoption("--suite")
    application = framework_config.get("framework", "application")
    selected = [
        item
        for item in items
        if matches_application(item.path.relative_to(config.rootpath), application)
        and (suite is None or matches_suite(item, suite))
    ]
    selected_ids = {id(item) for item in selected}
    deselected = [item for item in items if id(item) not in selected_ids]
    items[:] = selected
    if deselected:
        config.hook.pytest_deselected(items=deselected)


def pytest_collection_finish(session):
    cloud_diagnostic = session.config.rootpath / "diagnostics" / "test_cloud_session.py"
    if session.config.appiumfw_provider == "local" and any(
        item.path == cloud_diagnostic for item in session.items
    ):
        raise pytest.UsageError("Cloud diagnostic requires the LambdaTest provider")

    if session.config.appiumfw_provider == "lambdatest" and not session.config.option.collectonly:
        for item in session.items:
            if item.path == cloud_diagnostic:
                continue
            if not item.path.is_relative_to(
                session.config.rootpath / "tests"
            ) or not item.get_closest_marker("mobile"):
                raise pytest.UsageError(
                    "Cloud runtime requires mobile application tests or the cloud diagnostic"
                )

    if any(item.get_closest_marker("flaky") for item in session.items):
        raise pytest.UsageError("Use centralized retry settings instead of flaky markers")

    logger.info(
        "Total test cases collected: %s",
        len(session.items),
    )


# ============================================================
# INDIVIDUAL TEST START HOOK
# ============================================================


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    assignment = getattr(item.config, "appiumfw_assignment", None)
    if assignment is None:
        pytest.fail(
            "No device assignment: parallel tests must execute in an assigned xdist worker",
            pytrace=False,
        )

    item.assigned_device = assignment["device_id"]

    item.worker_id = get_worker_id()

    item.attempt_number = (
        getattr(
            item,
            "attempt_number",
            0,
        )
        + 1
    )

    for attribute in (
        "rep_setup",
        "rep_call",
        "rep_teardown",
        "recording_path",
        "cloud_session_details",
        "active_appium_driver",
    ):
        if hasattr(item, attribute):
            delattr(item, attribute)

    logger.info(
        "Attempt %s | %s",
        item.attempt_number,
        item.nodeid,
    )

    logger.info("-" * 70)

    logger.info(
        "TEST STARTED: %s",
        item.nodeid,
    )

    # Apply automatic Allure classifications

    AllureClassificationManager.apply_classifications(item)


# ============================================================
# TEST EXECUTION REPORT HOOK
# ============================================================


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):

    outcome = yield

    report = outcome.get_result()

    setattr(
        item,
        f"rep_{report.when}",
        report,
    )

    # --------------------------------------------------------
    # Test case identification
    # --------------------------------------------------------

    marker = item.get_closest_marker("test_case_id")

    test_case_id = "UNMAPPED"

    if marker:
        test_case_id = marker.kwargs.get(
            "id",
            marker.args[0] if marker.args else "UNMAPPED",
        )

    report.test_case_id = test_case_id
    report.worker_id = get_worker_id()

    report.device_id = getattr(
        item,
        "assigned_device",
        "UNASSIGNED",
    )
    report.attempt_number = getattr(
        item,
        "attempt_number",
        1,
    )

    # --------------------------------------------------------
    # Capture failure artifacts
    # --------------------------------------------------------

    if report.failed:
        reason = infrastructure_reason(
            call.excinfo.value if call.excinfo else None, WebDriverException
        )
        report.infrastructure_error = reason is not None
        if report.infrastructure_error:
            report.user_properties.append(("failure_category", "infrastructure"))
            report.user_properties.append(("infrastructure_reason", reason))
            logger.warning("Infrastructure failure classified: %s", reason)
        try:
            appium_driver = getattr(item, "active_appium_driver", None)

            if appium_driver is not None and not report.infrastructure_error:
                artifacts = ArtifactManager.capture_failure(
                    driver=appium_driver,
                    test_name=(f"attempt_{item.attempt_number}_{item.nodeid}"),
                    phase=report.when,
                )

                report.failure_artifacts = {
                    key: str(value) if value is not None else None
                    for key, value in artifacts.items()
                }

                logger.info(
                    "Failure screenshot: %s",
                    artifacts.get("screenshot"),
                )

                logger.info(
                    "Failure page source: %s",
                    artifacts.get("page_source"),
                )

            elif report.infrastructure_error:
                logger.warning(
                    "Failure screenshot/XML skipped: infrastructure failure (%s)", reason
                )
            else:
                logger.warning("Failure artifacts skipped: Driver unavailable")

        except Exception:
            logger.exception("Unexpected error while collecting failure artifacts")

        # ----------------------------------------------------
        # Attach failure evidence to HTML report
        # ----------------------------------------------------

        try:
            HTMLReportManager.attach_failure_evidence(report)

        except Exception:
            logger.exception("HTML failure evidence attachment failed")

        try:
            AllureReportManager.attach_failure_evidence(report)

        except Exception:
            logger.exception("Allure failure evidence attachment failed")

    # --------------------------------------------------------
    # Log test execution results
    # --------------------------------------------------------

    if report.when == "call":
        if report.passed:
            logger.info(
                "TEST BODY PASSED: %s | Duration: %.2f seconds",
                item.nodeid,
                report.duration,
            )

        elif report.failed:
            logger.error(
                "TEST FAILED: %s | Duration: %.2f seconds",
                item.nodeid,
                report.duration,
            )

        elif report.skipped:
            logger.info(
                "TEST SKIPPED: %s",
                item.nodeid,
            )

    elif report.when in ("setup", "teardown"):
        if report.failed:
            logger.error(
                "TEST %s FAILED: %s",
                report.when.upper(),
                item.nodeid,
            )

        elif report.skipped:
            logger.info(
                "TEST %s SKIPPED: %s",
                report.when.upper(),
                item.nodeid,
            )

    # --------------------------------------------------------
    # Teardown reporting
    # --------------------------------------------------------

    if report.when == "teardown":
        details = getattr(item, "cloud_session_details", None)
        if details:
            report.cloud_session_details = details
            try:
                if HTMLReportManager.is_enabled():
                    from pytest_html import extras

                    report.extras = list(getattr(report, "extras", []) or [])
                    report.extras.append(
                        extras.text(json.dumps(details, indent=2), name="Cloud session")
                    )
                if AllureReportManager.is_enabled():
                    import allure

                    allure.attach(
                        json.dumps(details, indent=2),
                        name="Cloud session",
                        attachment_type=allure.attachment_type.JSON,
                    )
            except Exception:
                logger.exception("Cloud metadata attachment failed")
        try:
            HTMLReportManager.attach_recording(
                report,
                getattr(
                    item,
                    "recording_path",
                    None,
                ),
            )

        except Exception:
            logger.exception("HTML recording attachment failed")

        try:
            AllureReportManager.attach_recording(
                getattr(
                    item,
                    "recording_path",
                    None,
                )
            )

        except Exception:
            logger.exception("Allure recording attachment failed")

        if excel_report_manager is not None:
            try:
                excel_report_manager.collect_result(item)

            except Exception:
                logger.exception(
                    "Excel result collection failed: %s",
                    item.nodeid,
                )


# ============================================================
# INDIVIDUAL TEST COMPLETION HOOK
# ============================================================


def pytest_runtest_logfinish(nodeid, location):

    logger.info(
        "TEST EXECUTION COMPLETED: %s",
        nodeid,
    )

    logger.info("-" * 70)


# ============================================================
# PYTEST SESSION COMPLETION HOOK
# ============================================================


def pytest_sessionfinish(session, exitstatus):

    if session.config.option.collectonly:
        return

    if hasattr(session.config, "workerinput"):
        if excel_report_manager is not None:
            session.config.workeroutput["appiumfw_records"] = excel_report_manager.export_records()

        logger.info(
            "Worker execution records exported | Worker: %s",
            get_worker_id(),
        )

        return

    if getattr(
        session.config,
        "appiumfw_worker_error",
        False,
    ):
        exitstatus = pytest.ExitCode.TESTS_FAILED

        session.exitstatus = exitstatus
    logger.info("=" * 70)

    logger.info("AUTOMATION TEST SESSION COMPLETED")

    logger.info(
        "Total test cases collected: %s",
        session.testscollected,
    )

    logger.info(
        "Total failed reports: %s",
        session.testsfailed,
    )

    logger.info(
        "Pytest exit status: %s",
        int(exitstatus),
    )

    # --------------------------------------------------------
    # Generate Excel report
    # --------------------------------------------------------

    json_report_path = None
    if excel_report_manager is not None:
        try:
            report_path = excel_report_manager.generate_report()

            if report_path is not None:
                logger.info(
                    "Final Excel report: %s",
                    report_path,
                )

        except Exception:
            logger.exception("Excel report generation failed")

        # ----------------------------------------------------
        # Generate JSON report
        # ----------------------------------------------------

        try:
            json_report_manager = JSONReportManager()

            json_report_path = json_report_manager.generate_report(
                headers=excel_report_manager.HEADERS,
                records=excel_report_manager.records,
                exit_status=exitstatus,
                suite=session.config.getoption("--suite") or "custom",
            )

            if json_report_path is not None:
                logger.info(
                    "Final JSON report: %s",
                    json_report_path,
                )

        except Exception:
            logger.exception("JSON report generation failed")

    from ai.session_analysis import analyze_session

    analyze_session(json_report_path, logger)

    logger.info("=" * 70)


@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):

    worker_id = node.gateway.id

    if error is not None:
        logger.error(
            "Worker terminated unexpectedly | Worker: %s | Error: %s",
            worker_id,
            error,
        )

        node.config.appiumfw_worker_error = True

    worker_output = (
        getattr(
            node,
            "workeroutput",
            {},
        )
        or {}
    )

    records = worker_output.get(
        "appiumfw_records",
    )

    if records is None:
        logger.error(
            "No execution records received | Worker: %s",
            worker_id,
        )

        node.config.appiumfw_worker_error = True

        return

    if excel_report_manager is None:
        node.config.appiumfw_worker_error = True

        logger.error("Controller report manager unavailable")

        return

    try:
        excel_report_manager.merge_worker_records(records)

        logger.info(
            "Worker results consolidated | Worker: %s | Records: %s",
            worker_id,
            len(records),
        )

    except Exception:
        node.config.appiumfw_worker_error = True

        logger.exception(
            "Worker result consolidation failed | Worker: %s",
            worker_id,
        )
