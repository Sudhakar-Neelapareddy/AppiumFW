import json

from ai.advanced import compare_images, review, summarize


def test_summary():
    report = {
        "pytest_exit_status": 1,
        "test_results": [
            {"Status": "FAILED", "TestFile": "diagnostics/test_failure_retry.py"},
            {"Status": "PASSED", "Flaky": True},
        ],
    }
    result = summarize(report)
    assert result["pytest_exit_status"] == 1
    assert result["findings"][0]["diagnostic"]
    assert result["findings"][1]["flaky"]


def test_review(tmp_path):
    source = tmp_path / "draft.json"
    source.write_text("{}")
    result = json.loads(review(source, "approved", "QA", tmp_path).read_text())
    assert result["decision"] == "approved"
    assert len(result["sha256"]) == 64
    assert source.read_text() == "{}"


def test_visual(tmp_path):
    from PIL import Image

    a, b = tmp_path / "a.png", tmp_path / "b.png"
    image = Image.new("RGB", (2, 2))
    image.save(a)
    image.putpixel((0, 0), (255, 0, 0))
    image.save(b)
    assert compare_images(a, b)["changed_percent"] == 25
    assert compare_images(a, a)["changed_percent"] == 0
