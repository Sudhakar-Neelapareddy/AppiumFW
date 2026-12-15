"""Standalone CLI; no AI credentials needed."""

import argparse
import json
from pathlib import Path

from ai.provider import AIError
from defect_tracking.attachments import execute as attachment_execute
from defect_tracking.attachments import preview as attachment_preview
from defect_tracking.configuration import TrackerConfig
from defect_tracking.manager import dispatch, export_excel
from defect_tracking.remote import search, status
from defect_tracking.reopen import execute as reopen_execute
from defect_tracking.reopen import preview as reopen_preview


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command",
        choices=(
            "check",
            "preview",
            "export",
            "submit",
            "status",
            "search",
            "reopen-preview",
            "reopen",
            "attachment-preview",
            "attach",
        ),
    )
    parser.add_argument("--config", type=Path, default=Path("config/defect_tracking.ini"))
    parser.add_argument("--report", type=Path)
    parser.add_argument("--output", type=Path, default=Path("reports/defect_tracking"))
    parser.add_argument("--issue-id")
    parser.add_argument("--title")
    parser.add_argument("--evidence")
    parser.add_argument("--index", type=int, default=0)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--approval", type=Path)
    try:
        args = parser.parse_args()
        if args.command == "export":
            if not args.report:
                parser.error("--report required")
            print(export_excel(args.report, args.output))
            return 0
        config = TrackerConfig.load(args.config)
        if args.command == "check":
            print(f"Configuration valid: enabled={config.enabled}, provider={config.provider}")
            return 0
        if args.command == "status":
            if not args.issue_id:
                parser.error("--issue-id required")
            print(json.dumps(status(config, args.issue_id), indent=2))
            return 0
        if args.command == "search":
            if not args.title:
                parser.error("--title required")
            print(json.dumps(search(config, args.title), indent=2))
            return 0
        if args.command in {"reopen-preview", "reopen"}:
            if not args.issue_id:
                parser.error("--issue-id required")
            if args.command == "reopen-preview":
                print(reopen_preview(config, args.issue_id, args.output))
            else:
                if not (args.preview and args.approval):
                    parser.error("--preview and --approval required")
                print(
                    reopen_execute(config, args.issue_id, args.preview, args.approval, args.output)
                )
            return 0
        if args.command in {"attachment-preview", "attach"}:
            if not (args.issue_id and args.evidence):
                parser.error("--issue-id and --evidence required")
            if args.command == "attachment-preview":
                print(attachment_preview(config, args.issue_id, args.evidence, args.output))
            else:
                if not (args.preview and args.approval):
                    parser.error("--preview and --approval required")
                print(
                    attachment_execute(
                        config,
                        args.issue_id,
                        args.evidence,
                        args.preview,
                        args.approval,
                        args.output,
                    )
                )
            return 0
        if not args.report:
            parser.error("--report required")
        execute = args.command == "submit"
        if execute and not (args.preview and args.approval):
            parser.error("--preview and --approval required")
        approval = (args.preview, args.approval) if execute else None
        print(dispatch(config, args.report, args.output, args.index, approval, execute))
        return 0
    except (AIError, ValueError, OSError, KeyError, TypeError, IndexError, AttributeError) as error:
        safe_messages = {
            "Remote duplicate candidates found; reconcile before submission": "Remote duplicate candidates found. Review existing tickets before submission.",
            "External tracker must be enabled": "Enable an external provider in config/defect_tracking.ini before remote operations.",
            "Tracker credentials missing": "Configure the required tracker credential environment variables.",
            "Tracker credentials missing or invalid": "Configure valid tracker credential environment variables.",
            "Tracker authentication failed": "Tracker authentication failed. Check credentials.",
            "Tracker permission denied": "Tracker permission denied. Check access rights.",
            "Remote resource not found": "Remote resource not found. Check the project and issue ID.",
            "Tracker rate limit reached": "Tracker rate limit reached. Try again later.",
            "Remote read failed": "Remote read failed. Check connectivity and provider configuration.",
        }
        print("Defect operation failed: " + safe_messages.get(str(error), type(error).__name__))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
