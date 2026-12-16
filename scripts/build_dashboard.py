"""Offline aggregate dashboard; never publishes raw test evidence."""

import argparse
import html
import json
from collections import Counter, defaultdict
from pathlib import Path


def aggregate(root):
    groups = defaultdict(Counter)
    devices = defaultdict(Counter)
    history = defaultdict(Counter)
    seen = set()
    rejected = 0
    for path in sorted(root.glob("*/json/**/execution_results_*.json")):
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(report, dict):
                raise ValueError("Invalid report object")
            app = path.relative_to(root).parts[0]
            if report.get("framework") != "AppiumFW" or report.get("application", app) != app:
                raise ValueError("Report mismatch")
            rows = report["test_results"]
            if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                raise ValueError("Invalid rows")
            run_id = report.get("run_id")
            if run_id is not None and not isinstance(run_id, str):
                raise ValueError("Invalid run ID")
            key = (app, run_id or path.name)
            if key in seen:
                continue
            seen.add(key)
            day = str(report.get("generated_at", "unknown"))[:10]
            for row in rows:
                status = row.get("Status")
                status = status if status in ("PASSED", "FAILED", "SKIPPED") else "OTHER"
                for counter in (
                    groups[app],
                    devices[(app, str(row.get("Device") or "unknown"))],
                    history[day],
                ):
                    counter[status] += 1
                    counter["INFRA"] += row.get("FailureCategory") == "infrastructure"
        except (OSError, ValueError, KeyError, TypeError):
            rejected += 1
    return groups, devices, history, len(seen), rejected


def recovery_statistics(root):
    counts = defaultdict(Counter)
    for path in sorted(root.glob("*/ai_healing/**/*.json")):
        try:
            if path.stat().st_size > 2_000_000:
                continue
            item = json.loads(path.read_text())
            app = path.relative_to(root).parts[0]
            if item.get("kind") == "runtime_healing":
                counts[app]["Recommendations"] += 1
            elif item.get("kind") == "recovery_audit":
                result = item.get("result")
                if result in ("candidate_returned", "rejected"):
                    counts[app][result] += 1
        except (OSError, ValueError, AttributeError):
            continue
    return counts


def render(data, recovery=None):
    groups, devices, history, runs, rejected = data

    def table(title, values):
        rows = []
        for key, counts in sorted(values.items()):
            label = " / ".join(key) if isinstance(key, tuple) else key
            cells = "".join(
                f"<td>{counts[s]}</td>" for s in ("PASSED", "FAILED", "SKIPPED", "OTHER", "INFRA")
            )
            rows.append(f"<tr><th>{html.escape(label)}</th>{cells}</tr>")
        return f"<h2>{title}</h2><table><tr><th>Group</th><th>Passed</th><th>Failed</th><th>Skipped</th><th>Other</th><th>Infrastructure (subset)</th></tr>{''.join(rows)}</table>"

    ai_rows = "".join(
        "<tr><th>"
        + html.escape(app)
        + "</th>"
        + "".join(
            f"<td>{counts[k]}</td>" for k in ("Recommendations", "candidate_returned", "rejected")
        )
        + "</tr>"
        for app, counts in sorted((recovery or {}).items())
    )
    ai_table = (
        "<h2>AI recovery artifacts</h2><p>Candidate returned does not imply a passed test. Counts include only application-scoped artifacts.</p><table><tr><th>Application</th><th>Recommendations</th><th>Candidate returned</th><th>Rejected</th></tr>"
        + ai_rows
        + "</table>"
    )
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>AppiumFW dashboard</title>'
        "<style>body{font:16px system-ui;margin:3rem;color:#172033}table{border-collapse:collapse;width:100%;margin-bottom:2rem}th,td{padding:.7rem;border:1px solid #ccd3df;text-align:left}tr:first-child{background:#e8edf5}</style>"
        f"<h1>AppiumFW execution dashboard</h1><p>Runs: {runs} | Unreadable or invalid reports: {rejected}</p>"
        + table("Applications", groups)
        + table("Devices", devices)
        + table("Daily history", history)
        + ai_table
        + "</html>"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=Path("reports"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/dashboard/index.html"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        render(aggregate(args.reports), recovery_statistics(args.reports)), encoding="utf-8"
    )
    print(args.output)


if __name__ == "__main__":
    main()
