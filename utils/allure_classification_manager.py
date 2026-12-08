import allure

from config.config_reader import config
from utils.allure_report_manager import AllureReportManager
from utils.logger import get_logger, get_worker_id

logger = get_logger("AllureClassificationManager")


class AllureClassificationManager:
    # ========================================================
    # CLASSIFICATION MAPPINGS
    # ========================================================

    FEATURE_MAPPING = {
        "framework": "Framework Validation",
        "home": "Home Module",
        "sell": "Sell Module",
        "buy": "Buy Module",
        "repair": "Repair Module",
        "search": "Search Module",
        "location": "Location Module",
        "validation": "Validation Module",
    }

    SEVERITY_MAPPING = {
        "critical": allure.severity_level.CRITICAL,
        "high": allure.severity_level.CRITICAL,
        "medium": allure.severity_level.NORMAL,
        "low": allure.severity_level.MINOR,
    }

    TAG_MAPPING = {
        "smoke": "Smoke",
        "sanity": "Sanity",
        "regression": "Regression",
        "functional": "Functional",
        "e2e": "End-to-End",
        "positive": "Positive",
        "negative": "Negative",
        "mobile": "Mobile",
        "framework": "Framework",
    }

    # ========================================================
    # GET PYTEST MARKERS
    # ========================================================

    @staticmethod
    def get_marker_names(item):

        return {marker.name for marker in item.iter_markers()}

    # ========================================================
    # TEST CASE IDENTIFICATION
    # ========================================================

    @staticmethod
    def get_test_case_id(item):

        marker = item.get_closest_marker("test_case_id")

        if marker is None:
            return "UNMAPPED"

        return str(
            marker.kwargs.get(
                "id",
                marker.args[0] if marker.args else "UNMAPPED",
            )
        )

    # ========================================================
    # FEATURE IDENTIFICATION
    # ========================================================

    @classmethod
    def get_feature(cls, marker_names):

        for marker, feature in cls.FEATURE_MAPPING.items():
            if marker in marker_names:
                return feature

        return "General Validation"

    # ========================================================
    # SEVERITY IDENTIFICATION
    # ========================================================

    @classmethod
    def get_severity(cls, marker_names):

        for marker, severity in cls.SEVERITY_MAPPING.items():
            if marker in marker_names:
                return severity

        return allure.severity_level.NORMAL

    # ========================================================
    # STORY IDENTIFICATION
    # ========================================================

    @staticmethod
    def get_story(item):

        module_name = item.path.stem

        return module_name.removeprefix("test_").replace("_", " ").title()

    # ========================================================
    # TAG IDENTIFICATION
    # ========================================================

    @classmethod
    def get_tags(cls, marker_names):

        return [tag for marker, tag in cls.TAG_MAPPING.items() if marker in marker_names]

    # ========================================================
    # APPLY ALLURE CLASSIFICATIONS
    # ========================================================

    @classmethod
    def apply_classifications(cls, item):

        if not AllureReportManager.is_enabled():
            return

        try:
            marker_names = cls.get_marker_names(item)

            test_case_id = cls.get_test_case_id(item)

            feature = cls.get_feature(marker_names)

            severity = cls.get_severity(marker_names)

            story = cls.get_story(item)

            tags = cls.get_tags(marker_names)

            epic = (
                "Automation Framework"
                if "framework" in marker_names
                else "Cashify Mobile Application"
            )

            allure.dynamic.epic(epic)

            allure.dynamic.feature(feature)

            allure.dynamic.story(story)

            allure.dynamic.severity(severity)

            # ==========================================
            # RETRY ATTEMPT IDENTIFICATION
            # ==========================================

            attempt_number = getattr(
                item,
                "attempt_number",
                1,
            )

            allure.dynamic.label(
                "attempt_number",
                str(attempt_number),
            )

            allure.attach(
                str(attempt_number),
                name="Execution Attempt",
                attachment_type=allure.attachment_type.TEXT,
            )

            # ==========================================
            # WORKER AND DEVICE IDENTIFICATION - NEW
            # ==========================================

            worker_id = get_worker_id()

            device_id = getattr(
                item,
                "assigned_device",
                config.get("android", "device_name") if worker_id == "master" else "UNASSIGNED",
            )

            allure.dynamic.label(
                "worker",
                worker_id,
            )

            allure.dynamic.label(
                "device",
                str(device_id),
            )

            allure.dynamic.tag(f"worker:{worker_id}")

            allure.dynamic.tag(f"device:{device_id}")

            # ==========================================
            # TEST TAGS AND TEST CASE IDENTIFICATION
            # ==========================================

            if tags:
                allure.dynamic.tag(*tags)

            if test_case_id != "UNMAPPED":
                allure.dynamic.label(
                    "test_case_id",
                    test_case_id,
                )

                allure.dynamic.tag(test_case_id)

            logger.info(
                "Allure classification applied | Test Case: %s | Feature: %s | Story: %s",
                test_case_id,
                feature,
                story,
            )

        except Exception:
            logger.exception(
                "Allure classification failed: %s",
                item.nodeid,
            )
