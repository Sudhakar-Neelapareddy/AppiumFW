import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path
from xml.etree.ElementTree import ParseError

from ai.advanced import compare_images, read_json, review, save_draft, summarize
from ai.configuration import AIConfig
from ai.enterprise import submit
from ai.evidence_analysis import analyze as analyze_evidence
from ai.generation import generate
from ai.healing import plan
from ai.locators import candidates
from ai.provider import AIError, create_provider
from ai.quality_gate import select_regression, validate_scripts
from ai.report_analysis import analyze_report


def main():
    parser = argparse.ArgumentParser(description="AppiumFW AI foundation")
    parser.add_argument(
        "command",
        choices=[
            "validate-scripts",
            "select-regression",
            "check",
            "smoke",
            "analyze",
            "cases",
            "scripts",
            "data",
            "locators",
            "healing",
            "evidence",
            "summary",
            "visual",
            "review",
            "explore",
            "defects",
            "submit",
        ],
    )
    parser.add_argument("--changed", action="append", default=[])
    parser.add_argument("--report", type=Path)
    parser.add_argument("--requirements", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--app")
    parser.add_argument("--xml", type=Path)
    parser.add_argument("--target")
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--log", type=Path)
    parser.add_argument("--analyze-with-ai", action="store_true")
    parser.add_argument("--rank-with-ai", action="store_true")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--actual", type=Path)
    parser.add_argument("--decision", choices=["approved", "rejected"])
    parser.add_argument("--reviewer")
    parser.add_argument(
        "--tracker", choices=["jira", "azure", "linear", "github", "gitlab", "bugzilla"]
    )
    parser.add_argument("--site")
    parser.add_argument("--project")
    parser.add_argument("--assignee")
    parser.add_argument("--index", type=int, default=0)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--approval", type=Path)
    args = parser.parse_args()
    try:
        from ai.application_context import application_name, artifact_directory, report_scope

        application = application_name(args.app) if args.app else None
        run_id = None
        if args.report and args.command in {"analyze", "summary", "defects", "select-regression"}:
            source_app, run_id = report_scope(read_json(args.report))
            if application and source_app and application != source_app:
                raise ValueError("Report application mismatch")
            application = application or source_app
        if args.output is None:
            args.output = (
                artifact_directory(application, "ai_drafts", run_id)
                if application
                else Path("reports/ai_drafts")
            )
        config = AIConfig.load()
        budgets = {
            "analyze": 4096,
            "cases": 8192,
            "scripts": 16384,
            "data": 4096,
            "explore": 8192,
            "smoke": 64,
            "healing": 512,
            "evidence": 1024,
        }
        if args.command in budgets:
            config = replace(
                config, max_output_tokens=min(config.max_output_tokens, budgets[args.command])
            )
        if args.command == "check":
            print(f"AI configuration valid | enabled={config.enabled} | model={config.model}")
        elif args.command == "analyze":
            if args.report is None:
                parser.error("--report is required")
            output = analyze_report(args.report, create_provider(config))
            print(
                f"AI analysis saved: {output}" if output else "No failed or flaky tests to analyze"
            )
        elif args.command in {"cases", "scripts", "data"}:
            if args.requirements is None:
                parser.error("--requirements is required")
            print(
                "Draft saved:",
                generate(args.command, args.requirements, args.output, create_provider(config)),
            )
        elif args.command == "summary":
            if args.report is None:
                parser.error("--report is required")
            print(
                "Draft saved:",
                save_draft(args.output, "summary", summarize(read_json(args.report))),
            )
        elif args.command == "visual":
            if args.baseline is None or args.actual is None:
                parser.error("--baseline and --actual are required")
            print(
                "Draft saved:",
                save_draft(args.output, "visual", compare_images(args.baseline, args.actual)),
            )
        elif args.command == "review":
            if args.report is None or not args.decision or not args.reviewer:
                parser.error("--report, --decision and --reviewer are required")
            print("Review saved:", review(args.report, args.decision, args.reviewer, args.output))
        elif args.command == "explore":
            if args.requirements is None:
                parser.error("--requirements is required")
            print(
                "Draft saved:",
                generate("explore", args.requirements, args.output, create_provider(config)),
            )
        elif args.command == "submit":
            if not all((args.report, args.tracker, args.site, args.project)):
                parser.error("--report, --tracker, --site and --project required")
            approval = (args.preview, args.approval) if args.preview and args.approval else None
            print(
                "Submission record:",
                submit(
                    args.tracker,
                    args.report,
                    args.index,
                    args.project,
                    args.site,
                    args.assignee,
                    args.output,
                    approval,
                    args.execute,
                ),
            )
        elif args.command == "defects":
            if args.report is None:
                parser.error("--report is required")
            source_report = read_json(args.report)
            summary = summarize(source_report)
            drafts = [
                {
                    **f,
                    "application": source_report.get("application") or application,
                    "environment": source_report.get("environment"),
                    "title": "Investigate execution failure",
                    "status": "Unconfirmed",
                    "steps": "QA must reproduce and supply expected/actual results",
                }
                for f in summary["findings"]
                if not f["diagnostic"]
            ]
            print("Draft saved:", save_draft(args.output, "defects", {"items": drafts}))
        elif args.command in {"validate-scripts", "select-regression"}:
            if args.report is None:
                parser.error("--report is required")
            report = read_json(args.report)
            result = (
                validate_scripts(report)
                if args.command == "validate-scripts"
                else select_regression(report, args.changed)
            )
            print("Draft saved:", save_draft(args.output, args.command, result))
        elif args.command == "evidence":
            provider = create_provider(config) if args.analyze_with_ai else None
            result = analyze_evidence(args.screenshot, args.log, args.xml, provider)
            print("Draft saved:", save_draft(args.output, "evidence", result))
        elif args.command == "healing":
            if args.xml is None or not args.target:
                parser.error("--xml and --target are required")
            provider = create_provider(config) if args.rank_with_ai else None
            print(
                "Draft saved:",
                save_draft(args.output, "healing", plan(args.xml, args.target, provider)),
            )
        elif args.command == "locators":
            if args.xml is None or not args.target:
                parser.error("--xml and --target are required")
            print(json.dumps(candidates(args.xml, args.target), indent=2))
        else:
            result = create_provider(config).complete(
                "Reply with exactly AI_OK.", "Synthetic connectivity check."
            )
            if result != "AI_OK":
                raise AIError("Unexpected smoke response")
            print("AI connectivity verified")
        return 0
    except (AIError, ValueError, OSError, KeyError, TypeError, ParseError, ImportError) as error:
        print(f"AI check failed: {type(error).__name__}", file=sys.stderr)
        if isinstance(error, AIError):
            print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
