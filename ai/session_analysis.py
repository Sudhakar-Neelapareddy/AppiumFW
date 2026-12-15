"""Best-effort controller-side analysis; never changes pytest exit status."""

from ai.configuration import AIConfig
from ai.provider import create_provider
from ai.report_analysis import analyze_report


def analyze_session(report_path, logger):
    try:
        config = AIConfig.load()
        if not config.enabled:
            return
        if report_path is None:
            logger.warning("AI analysis skipped: JSON report unavailable")
            return
        output = analyze_report(report_path, create_provider(config))
        if output:
            logger.info("AI analysis saved: %s", output)
        else:
            logger.info("AI analysis skipped: no failed or flaky tests")
    except Exception as error:
        logger.warning("AI analysis failed (test results unchanged): %s", type(error).__name__)
