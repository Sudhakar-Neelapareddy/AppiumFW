from ai.quality_gate import select_regression, validate_scripts


def test_static_review_never_executes(tmp_path):
    target = tmp_path / "unsafe"
    result = validate_scripts(
        {"kind": "scripts", "items": [{"code": f'open({str(target)!r}, "w")', "scenario": "A"}]}
    )
    assert result["items"][0]["flags"] == ["review_call"]
    assert not result["items"][0]["execution_authorized"]
    assert not target.exists()


def test_invalid_and_duplicate():
    result = validate_scripts(
        {
            "kind": "scripts",
            "items": [{"code": "pass", "scenario": "A"}, {"code": "def :", "scenario": " a "}],
        }
    )
    assert result["items"][1]["flags"] == ["duplicate_scenario", "invalid_syntax"]


def test_regression_priority():
    result = select_regression(
        {
            "test_results": [
                {"TestCaseID": "A", "Status": "PASSED"},
                {"TestCaseID": "B", "Status": "FAILED", "TestFile": "tests/b.py"},
            ]
        },
        ["tests/b.py"],
    )
    assert result["items"][0]["test_case_id"] == "B"
    assert result["items"][0]["score"] == 2
    assert result["full_suite_required"]
