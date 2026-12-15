"""Local snapshot candidate inspection; never changes or executes locators."""

from collections import Counter
from xml.etree import ElementTree

from ai.provider import AIError


def candidates(path, target):
    if not target.strip() or path.stat().st_size > 2_000_000:
        raise AIError("Invalid target or XML size")
    raw = path.read_bytes()
    if b"<!" in raw or b"\x00" in raw:
        raise AIError("Unsupported XML")
    nodes = list(ElementTree.fromstring(raw).iter())
    attrs = {"resource-id": "id", "content-desc": "accessibility id"}
    counts = {a: Counter(n.get(a) for n in nodes if n.get(a)) for a in attrs}
    results = []
    for n in nodes:
        if target not in (n.get("text"), n.get("resource-id"), n.get("content-desc")):
            continue
        for attr, strategy in attrs.items():
            value = n.get(attr)
            if value and counts[attr][value] == 1:
                results.append({"strategy": strategy, "value": value, "snapshot_matches": 1})
    return {
        "review_status": "Pending QA review",
        "candidates": results,
        "limitation": "Snapshot uniqueness only; verify target identity, live matching and stability before use.",
    }
