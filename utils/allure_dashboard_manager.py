import argparse
import shutil
import subprocess

from utils.allure_report_manager import AllureReportManager
from utils.logger import get_logger

logger = get_logger("AllureDashboardManager")


class AllureDashboardManager:
    @staticmethod
    def get_allure_executable():

        executable = shutil.which("allure")

        if executable is None:
            raise RuntimeError("Allure CLI not found. Install using: brew install allure")

        return executable

    @classmethod
    def validate_results(cls):

        results_directory = AllureReportManager.get_results_directory()

        result_files = list(results_directory.glob("*-result.json"))

        if not result_files:
            raise RuntimeError(
                "No Allure execution results available. Execute the automation suite first."
            )

        logger.info(
            "Allure result files available: %s",
            len(result_files),
        )

        return results_directory

    @classmethod
    def restore_history(cls):

        results_directory = AllureReportManager.get_results_directory()

        report_directory = AllureReportManager.get_report_directory()

        previous_history = report_directory / "history"
        current_history = results_directory / "history"

        if not previous_history.is_dir():
            logger.info("No previous Allure history available")

            return False

        shutil.copytree(
            previous_history,
            current_history,
            dirs_exist_ok=True,
        )

        logger.info("Previous Allure history restored")

        return True

    @classmethod
    def generate_report(cls):

        executable = cls.get_allure_executable()

        results_directory = cls.validate_results()

        report_directory = AllureReportManager.get_report_directory()

        cls.restore_history()

        command = [
            executable,
            "generate",
            str(results_directory),
            "--output",
            str(report_directory),
            "--clean",
        ]

        logger.info("Generating Allure dashboard")

        subprocess.run(
            command,
            check=True,
        )

        logger.info(
            "Allure dashboard generated: %s",
            report_directory,
        )

        return report_directory

    @classmethod
    def open_report(cls):

        executable = cls.get_allure_executable()

        report_directory = AllureReportManager.get_report_directory()

        if not (report_directory / "index.html").is_file():
            raise RuntimeError("Allure dashboard not found. Generate the report first.")

        logger.info("Opening Allure dashboard")

        subprocess.run(
            [
                executable,
                "open",
                str(report_directory),
            ],
            check=True,
        )


def main():

    parser = argparse.ArgumentParser(description="AppiumFW Allure Dashboard Manager")

    parser.add_argument(
        "action",
        choices=["generate", "open", "generate-open"],
    )

    args = parser.parse_args()

    try:
        if args.action in ("generate", "generate-open"):
            AllureDashboardManager.generate_report()

        if args.action in ("open", "generate-open"):
            AllureDashboardManager.open_report()

    except (
        RuntimeError,
        OSError,
        subprocess.CalledProcessError,
    ):
        logger.exception("Allure dashboard operation failed")

        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
