import json
from types import SimpleNamespace

import pytest

from ai.generation import generate
from ai.locators import candidates
from ai.provider import AIError


class FakeProvider:
    config = SimpleNamespace(enabled=True, max_input_chars=12000)

    def complete(self, instructions, text):
        return json.dumps([{"scenario": "Synthetic", "data": "=1+1", "expected": "Rejected"}])


def test_generation(tmp_path):
    from openpyxl import load_workbook

    source = tmp_path / "requirements.txt"
    source.write_text("Synthetic requirements")
    result = generate("data", source, tmp_path, FakeProvider())
    assert json.loads(result.read_text())["review_status"] == "Pending QA review"
    assert load_workbook(result.with_suffix(".xlsx")).active["B2"].data_type == "s"


def test_invalid_generation(tmp_path):
    source = tmp_path / "requirements.txt"
    source.write_text("Synthetic requirements")
    with pytest.raises(AIError):
        generate("cases", source, tmp_path, FakeProvider())


def test_locator_candidates(tmp_path):
    source = tmp_path / "screen.xml"
    source.write_text(
        '<hierarchy><node text="Continue" resource-id="button" content-desc="Next"/><node resource-id="button"/></hierarchy>'
    )
    assert candidates(source, "Continue")["candidates"] == [
        {"strategy": "accessibility id", "value": "Next", "snapshot_matches": 1}
    ]
