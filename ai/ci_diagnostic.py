"""Opt-in synthetic Claude diagnostic; no device or business data required."""

import json
from dataclasses import replace
from pathlib import Path

from ai.configuration import AIConfig
from ai.provider import AIError, create_provider
from ai.report_analysis import analyze_report


def run(root):
    root.mkdir(parents=True, exist_ok=True)
    status = {"connectivity": "pending", "analysis": "pending", "synthetic": True}
    try:
        config = AIConfig.load()
        if not config.enabled or config.provider != "claude":
            raise AIError("Claude must be explicitly enabled")
        provider = create_provider(replace(config, max_output_tokens=64))
        if (
            provider.complete("Reply with exactly AI_OK.", "Synthetic connectivity check.")
            != "AI_OK"
        ):
            raise AIError("Unexpected connectivity response")
        status["connectivity"] = "passed"
        status["connectivity_usage"] = provider.usage
        source = root / "json" / "synthetic.json"
        source.parent.mkdir(exist_ok=True)
        source.write_text(
            json.dumps(
                {
                    "test_results": [
                        {
                            "TestCaseID": "CI_SYNTHETIC_001",
                            "TestFile": "diagnostics/test_failure_retry.py",
                            "Status": "FAILED",
                            "Flaky": False,
                            "AttemptHistory": [
                                {
                                    "attempt": 1,
                                    "status": "FAILED",
                                    "failure_phase": "call",
                                    "failure_reason": "AssertionError",
                                }
                            ],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        provider = create_provider(
            replace(config, max_output_tokens=min(config.max_output_tokens, 4096))
        )
        output = analyze_report(source, provider)
        if output is None:
            raise AIError("Missing diagnostic analysis")
        findings = json.loads(output.read_text(encoding="utf-8"))["analysis"]
        if (
            len(findings) != 1
            or findings[0]["category"] != "diagnostic"
            or findings[0]["test_case_id"] != "CI_SYNTHETIC_001"
        ):
            raise AIError("Unexpected diagnostic mapping")
        if not all(output.with_suffix(ext).is_file() for ext in (".html", ".xlsx")):
            raise AIError("Missing diagnostic exports")
        status["analysis"] = "passed"
        status["analysis_usage"] = provider.usage
        print("Claude connectivity and synthetic analysis verified")
        return 0
    except Exception as error:
        status["error_type"] = type(error).__name__
        print(f"Claude diagnostic failed: {type(error).__name__}")
        return 1
    finally:
        (root / "status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(run(Path("artifacts/ci/ai-diagnostic")))
