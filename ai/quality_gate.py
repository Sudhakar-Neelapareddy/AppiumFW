"""Review-only static checks and deterministic regression recommendations."""

import ast
from collections import Counter

from ai.provider import AIError


def validate_scripts(draft):
    items = draft.get("items")
    if draft.get("kind") != "scripts" or not isinstance(items, list) or len(items) > 100:
        raise AIError("Expected bounded scripts draft")
    results = []
    seen = set()
    for index, item in enumerate(items):
        if not isinstance(item, dict) or not isinstance(item.get("code"), str):
            raise AIError("Invalid script item")
        code = item["code"]
        flags = set()
        scenario = " ".join(str(item.get("scenario", "")).casefold().split())
        if scenario and scenario in seen:
            flags.add("duplicate_scenario")
        seen.add(scenario)
        if len(code) > 50000 or not code.strip():
            flags.add("invalid_size")
        else:
            try:
                tree = ast.parse(code)
                compile(tree, "<draft>", "exec")
                for node in ast.walk(tree):
                    if isinstance(node, (ast.Import, ast.ImportFrom)):
                        names = (
                            [a.name for a in node.names]
                            if isinstance(node, ast.Import)
                            else [node.module or ""]
                        )
                        if any(
                            n.split(".")[0] not in {"pytest", "pages", "appium", "selenium"}
                            for n in names
                        ):
                            flags.add("review_import")
                    if isinstance(node, ast.Call):
                        name = getattr(node.func, "id", getattr(node.func, "attr", ""))
                        if name in {
                            "eval",
                            "exec",
                            "open",
                            "compile",
                            "__import__",
                            "system",
                            "popen",
                            "run",
                            "unlink",
                            "rmtree",
                        }:
                            flags.add("review_call")
                    if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
                        flags.add("review_dunder")
            except (SyntaxError, ValueError, RecursionError):
                flags.add("invalid_syntax")
        results.append({"index": index, "flags": sorted(flags), "execution_authorized": False})
    return {"items": results, "limitation": "Static review only; not a sandbox or proof of safety."}


def select_regression(report, changed):
    rows = report.get("test_results")
    if (
        not isinstance(rows, list)
        or len(rows) > 10000
        or not all(isinstance(r, dict) for r in rows)
    ):
        raise AIError("Invalid execution report")
    paths = set(changed)
    counts = Counter(str(r.get("TestCaseID")) for r in rows)
    results = []
    for row in rows:
        identifier = str(row.get("TestCaseID", ""))
        if not identifier or identifier == "None":
            continue
        reasons = []
        if row.get("Status") == "FAILED":
            reasons.append("previous_failure")
        if row.get("Flaky") is True:
            reasons.append("previous_flaky")
        if str(row.get("TestFile", "")) in paths:
            reasons.append("changed_test_file")
        if counts[identifier] > 1:
            reasons.append("duplicate_id_review")
        results.append({"test_case_id": identifier, "score": len(reasons), "reasons": reasons})
    return {
        "items": sorted(results, key=lambda r: (-r["score"], r["test_case_id"])),
        "full_suite_required": True,
        "limitation": "Single-run heuristic; no dependency mapping or automatic test exclusion.",
    }
