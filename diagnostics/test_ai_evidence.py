from ai.evidence import failed_evidence, inspect_hierarchy


def test_failed_attempt_preserved():
    row = {
        "AttemptHistory": [
            {"attempt": 1, "status": "FAILED", "screenshot": "first.png"},
            {"attempt": 2, "status": "PASSED"},
        ]
    }
    assert failed_evidence(row)[0]["screenshot"] == "first.png"
    assert len(failed_evidence(row)) == 1


def test_hierarchy_counts(tmp_path):
    path = tmp_path / "sample.xml"
    path.write_text(
        '<hierarchy><node resource-id="private" text="secret"/><node resource-id="private"/></hierarchy>'
    )
    result = inspect_hierarchy(path, tmp_path)
    assert result["duplicate_resource_ids"] == 1
    assert "private" not in str(result) and "secret" not in str(result)
    assert not inspect_hierarchy(path, tmp_path / "other")["available"]
    path.write_text("<!DOCTYPE x><x/>")
    assert not inspect_hierarchy(path, tmp_path)["available"]
