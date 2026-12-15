"""Offline CI export: never submits tickets or reads tracker credentials."""

import argparse
from pathlib import Path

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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=Path("reports/ai_drafts"))
    parser.add_argument("--output", type=Path, default=Path("reports/defect_tracking"))
    args = parser.parse_args()
    return run(args.source, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
