"""Offline CI export: never submits tickets or reads tracker credentials."""

import argparse
from pathlib import Path

from ai.advanced import read_json
from ai.application_context import application_name, artifact_directory, report_scope
from ai.provider import AIError
from defect_tracking.manager import export_excel


def run(source_dir, output):
    drafts = sorted(source_dir.glob("defects_*.json"))
    if len(drafts) != 1:
        print("Defect export skipped: expected exactly one draft.")
        return 1
    try:
        export_excel(drafts[0], output)
    except Exception as error:
        print(f"Defect export failed: {type(error).__name__}")
        return 1
    print("Offline defect Excel export completed.")
    return 0


def run_report(report_path, application, root=Path("reports")):
    """Export only the draft for this execution report's application and run."""
    try:
        application = application_name(application)
        report = read_json(report_path)
        if not isinstance(report, dict):
            raise ValueError("Expected execution report")
        source_app, run_id = report_scope(report)
        if source_app != application or run_id is None:
            raise ValueError("Execution report scope mismatch or missing run ID")
    except (AIError, OSError, ValueError) as error:
        print(f"Defect export rejected: {type(error).__name__}")
        return 1

    source = artifact_directory(application, "ai_drafts", run_id, root=root)
    output = Path(root) / application / "defect_tracking" / run_id
    return run(source, output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--app")
    args = parser.parse_args()
    if args.report is not None:
        if not args.app or args.source is not None or args.output is not None:
            parser.error("--report requires --app and cannot be combined with --source/--output")
        return run_report(args.report, args.app)
    if args.app is not None:
        parser.error("--app requires --report")
    return run(
        args.source or Path("reports/ai_drafts"),
        args.output or Path("reports/defect_tracking"),
    )


if __name__ == "__main__":
    raise SystemExit(main())
