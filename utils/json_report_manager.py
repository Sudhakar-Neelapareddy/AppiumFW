import json
from datetime import datetime
from uuid import uuid4

from config.config_reader import config
from utils.json_writer import JSONWriter
from utils.logger import get_logger, get_worker_id

logger = get_logger("JSONReportManager")


class JSONReportManager:
    def __init__(self):

        self.enabled = config.get_boolean("json", "report_enabled")

        self.writer = None

        if self.enabled and get_worker_id() == "master":
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

            unique_id = uuid4().hex[:8]

            prefix = config.get("json", "report_prefix")

            file_name = f"{prefix}_{timestamp}_{unique_id}.json"

            self.writer = JSONWriter(file_name)

    @staticmethod
    def convert_records(headers, records):

        results = [dict(zip(headers, record, strict=True)) for record in records]

        for result in results:
            result["AttemptHistory"] = json.loads(result["AttemptHistory"])
            result["CloudSessionDetails"] = json.loads(result["CloudSessionDetails"])

        return results

    @staticmethod
    def generate_summary(records):

        total = len(records)

        passed = sum(record.get("Status") == "PASSED" for record in records)

        failed = sum(record.get("Status") == "FAILED" for record in records)

        skipped = sum(record.get("Status") == "SKIPPED" for record in records)

        incomplete = total - passed - failed - skipped

        pass_percentage = round((passed / total) * 100, 2) if total else 0

        total_duration = round(
            sum(record.get("TotalDuration", 0) for record in records),
            2,
        )

        return {
            "total_tests": total,
            "flaky_tests": sum(bool(record.get("Flaky")) for record in records),
            "total_attempts": sum(record.get("AttemptCount", 0) for record in records),
            "total_retries": sum(record.get("RetryCount", 0) for record in records),
            "passed": passed,
            "failed": failed,
            "infrastructure_failures": sum(
                r.get("FailureCategory") == "infrastructure" for r in records
            ),
            "skipped": skipped,
            "incomplete": incomplete,
            "pass_percentage": pass_percentage,
            "total_test_duration_seconds": total_duration,
        }

    @classmethod
    def generate_grouped_summary(
        cls,
        records,
        group_field,
    ):

        grouped_records = {}

        for record in records:
            group_name = record.get(group_field) or "UNKNOWN"

            grouped_records.setdefault(
                group_name,
                [],
            ).append(record)

        return {
            group_name: cls.generate_summary(group)
            for group_name, group in sorted(grouped_records.items())
        }

    @staticmethod
    def get_execution_details(records):

        workers = sorted({record.get("Worker") or "UNKNOWN" for record in records})

        devices = sorted({record["Device"] for record in records if record.get("Device")})

        parallel_enabled = config.get_boolean("parallel", "enabled")

        return {
            "execution_mode": ("parallel" if parallel_enabled else "sequential"),
            "configured_worker_count": (
                config.get_int("parallel", "workers") if parallel_enabled else 1
            ),
            "observed_worker_count": len(workers),
            "observed_device_count": len(devices),
            "workers": workers,
            "devices": devices,
        }

    def generate_report(
        self,
        headers,
        records,
        exit_status,
        suite="custom",
    ):

        if not self.enabled:
            return None

        if get_worker_id() != "master":
            logger.debug("JSON report generation skipped on worker")

            return None

        if self.writer is None:
            return None

        execution_records = self.convert_records(
            headers,
            records,
        )

        execution_details = self.get_execution_details(execution_records)

        report_data = {
            "framework": "AppiumFW",
            "application": config.get("framework", "application"),
            "run_id": config.config.get("framework", "run_id", fallback=None),
            "suite": suite,
            "environment": config.get("framework", "environment"),
            "device": (
                execution_details["devices"][0]
                if execution_details["execution_mode"] == "sequential"
                and len(execution_details["devices"]) == 1
                else None
            ),
            "generated_at": (datetime.now().astimezone().isoformat(timespec="seconds")),
            "pytest_exit_status": int(exit_status),
            "execution": execution_details,
            "summary": self.generate_summary(execution_records),
            "provider_summary": self.generate_grouped_summary(execution_records, "Provider"),
            "worker_summary": self.generate_grouped_summary(
                execution_records,
                "Worker",
            ),
            "device_summary": self.generate_grouped_summary(
                execution_records,
                "Device",
            ),
            "test_results": execution_records,
        }

        report_path = self.writer.write_data(report_data)

        logger.info(
            "JSON execution report generated: %s",
            report_path,
        )

        return report_path
