"""Standalone CLI; no AI credentials needed."""

import argparse
from pathlib import Path

from ai.provider import AIError
from defect_tracking.configuration import TrackerConfig
from defect_tracking.manager import dispatch, export_excel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("check", "preview", "export", "submit"))
    parser.add_argument("--config", type=Path, default=Path("config/defect_tracking.ini"))
    parser.add_argument("--report", type=Path)
    parser.add_argument("--output", type=Path, default=Path("reports/defect_tracking"))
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
        if not args.report:
            parser.error("--report required")
        execute = args.command == "submit"
        if execute and not (args.preview and args.approval):
            parser.error("--preview and --approval required")
        approval = (args.preview, args.approval) if execute else None
        print(dispatch(config, args.report, args.output, args.index, approval, execute))
        return 0
    except (AIError, ValueError, OSError, KeyError, TypeError) as error:
        print(f"Defect operation failed: {type(error).__name__}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
