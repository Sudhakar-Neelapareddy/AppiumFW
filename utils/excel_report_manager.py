import json
import re
from datetime import datetime
from uuid import uuid4

from config.config_reader import config
from utils.excel_writer import ExcelWriter
from utils.logger import get_logger, get_worker_id
from utils.run_context import failure_category

logger = get_logger("ExcelReportManager")


class ExcelReportManager:
    HEADERS = [
        "TestCaseID",
        "TestName",
        "TestFile",
        "Status",
        "Duration",
        "Environment",
        "Device",
        "ExecutionTime",
        "FailurePhase",
        "FailureReason",
        "Screenshot",
        "PageSource",
        "Recording",
        "NodeID",
        "AttemptCount",
        "RetryCount",
        "Flaky",
        "TotalDuration",
        "AttemptHistory",
        "Worker",
        "Provider",
        "CloudSessionID",
        "CloudSessionDetails",
        "FailureCategory",
    ]

    def __init__(self, collection_only=False):

        self.enabled = config.get_boolean("excel", "report_enabled")

        self.records = []
        self.attempts = {}
        self.record_indices = {}

        self.writer = None

        if self.enabled and not collection_only:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            unique_id = uuid4().hex[:8]

            prefix = config.get("excel", "report_prefix")

            file_name = f"{prefix}_{timestamp}_{unique_id}.xlsx"

            sheet_name = config.get("excel", "report_sheet")

            self.writer = ExcelWriter(
                file_name=file_name,
                sheet_name=sheet_name,
            )

            logger.info(
                "Excel report initialized: %s",
                file_name,
            )

    @staticmethod
    def get_test_case_id(item):

        marker = item.get_closest_marker("test_case_id")

        if marker:
            if "id" in marker.kwargs:
                return str(marker.kwargs["id"])
            if marker.args:
                return str(marker.args[0])

        match = re.search(
            r"TC_\d+",
            item.nodeid,
            re.IGNORECASE,
        )

        if match:
            return match.group().upper()

        return "UNMAPPED"

    @staticmethod
    def get_reports(item):

        return [
            report
            for phase in ("setup", "call", "teardown")
            if (
                report := getattr(
                    item,
                    f"rep_{phase}",
                    None,
                )
            )
            is not None
        ]

    @staticmethod
    def get_status(reports):

        if any(report.failed for report in reports):
            return "FAILED"

        if any(report.skipped for report in reports):
            return "SKIPPED"

        call_report = next(
            (report for report in reports if report.when == "call"),
            None,
        )

        if call_report is not None and call_report.passed:
            return "PASSED"

        return "INCOMPLETE"

    @staticmethod
    def get_failure_details(reports):

        failed_reports = [report for report in reports if report.failed]

        if not failed_reports:
            # Preserve skip reasons in the existing report schema. A skip is
            # not a failure; FailurePhase stays empty and Status stays SKIPPED.
            skipped_reports = [report for report in reports if report.skipped]
            return "", "\n".join(report.longreprtext for report in skipped_reports)

        failure_phase = ", ".join(report.when for report in failed_reports)

        failure_reason = "\n".join(report.longreprtext for report in failed_reports)

        return failure_phase, failure_reason

    @staticmethod
    def get_failure_artifacts(reports):

        screenshots = []

        page_sources = []

        for report in reports:
            artifacts = getattr(
                report,
                "failure_artifacts",
                {},
            )

            screenshot = artifacts.get("screenshot")

            page_source = artifacts.get("page_source")

            if screenshot:
                screenshots.append(str(screenshot))

            if page_source:
                page_sources.append(str(page_source))

        return (
            "\n".join(screenshots),
            "\n".join(page_sources),
        )

    @staticmethod
    def sanitize_value(value):

        if not isinstance(value, str):
            return value

        value = re.sub(
            r"[\x00-\x08\x0B\x0C\x0E-\x1F]",
            "",
            value,
        )

        if value.lstrip().startswith(("=", "+", "-", "@")):
            value = "'" + value

        return value[:32767]

    def collect_result(self, item):

        reports = self.get_reports(item)

        if not reports:
            logger.warning(
                "No execution reports found: %s",
                item.nodeid,
            )

            return

        status = self.get_status(reports)

        duration = round(
            sum(report.duration for report in reports),
            2,
        )

        failure_phase, failure_reason = self.get_failure_details(reports)

        screenshot, page_source = self.get_failure_artifacts(reports)

        recording = getattr(
            item,
            "recording_path",
            "",
        )

        record = [
            self.get_test_case_id(item),
            item.name,
            str(item.path),
            status,
            duration,
            config.get("framework", "environment"),
            getattr(
                item,
                "assigned_device",
                config.get("android", "device_name"),
            ),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            failure_phase,
            failure_reason,
            screenshot,
            page_source,
            str(recording or ""),
        ]

        cloud_details = getattr(item, "cloud_session_details", {})
        provider = getattr(item.config, "appiumfw_provider", "local")
        history = self.attempts.setdefault(item.nodeid, [])
        history.append(
            {
                "attempt": len(history) + 1,
                "status": status,
                "duration": duration,
                "failure_phase": failure_phase,
                "failure_reason": failure_reason,
                "failure_category": failure_category(reports),
                "screenshot": screenshot,
                "page_source": page_source,
                "recording": str(recording or ""),
                "provider": provider,
                "cloud_session": cloud_details,
            }
        )
        flaky = status == "PASSED" and any(
            attempt["status"] == "FAILED" for attempt in history[:-1]
        )
        record.extend(
            [
                item.nodeid,
                len(history),
                len(history) - 1,
                flaky,
                round(sum(attempt["duration"] for attempt in history), 2),
                json.dumps(history, ensure_ascii=False),
                get_worker_id(),
                provider,
                cloud_details.get("session_id", ""),
                json.dumps(cloud_details, ensure_ascii=False),
                failure_category(reports),
            ]
        )
        if item.nodeid in self.record_indices:
            self.records[self.record_indices[item.nodeid]] = record
        else:
            self.record_indices[item.nodeid] = len(self.records)
            self.records.append(record)

        logger.info(
            "Excel result collected: %s | Status: %s",
            item.nodeid,
            status,
        )

    def export_records(self):

        return [list(record) for record in self.records]

    def merge_worker_records(self, worker_records):

        node_index = self.HEADERS.index("NodeID")

        worker_index = self.HEADERS.index("Worker")

        validated_records = []

        existing_nodes = set(self.record_indices)

        for record in worker_records:
            if not isinstance(record, list):
                raise ValueError("Worker record must be a list")

            if len(record) != len(self.HEADERS):
                raise ValueError("Worker record does not match Excel report headers")

            node_id = record[node_index]

            worker_id = record[worker_index]

            if not isinstance(node_id, str) or not node_id:
                raise ValueError("Invalid test node ID")

            if not isinstance(worker_id, str) or not worker_id:
                raise ValueError("Invalid worker ID")

            if node_id in existing_nodes:
                raise RuntimeError(f"Duplicate test result received: {node_id}")

            existing_nodes.add(node_id)

            validated_records.append(list(record))

        for record in validated_records:
            node_id = record[node_index]

            self.record_indices[node_id] = len(self.records)

            self.records.append(record)

        logger.info(
            "Merged %s worker records | Total consolidated records: %s",
            len(validated_records),
            len(self.records),
        )

    def generate_report(self):

        if not self.enabled:
            return None

        if self.writer is None:
            return None

        self.writer.create_workbook(headers=self.HEADERS)

        if self.records:
            self.writer.append_rows(
                [[self.sanitize_value(value) for value in row] for row in self.records]
            )

        self.writer.format_sheet()

        logger.info(
            "Excel execution report generated: %s",
            self.writer.file_path,
        )

        logger.info(
            "Total Excel records: %s",
            len(self.records),
        )

        return self.writer.file_path
