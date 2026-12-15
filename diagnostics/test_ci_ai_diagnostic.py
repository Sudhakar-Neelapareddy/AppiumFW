import json
from types import SimpleNamespace

from ai import ci_diagnostic
from ai.configuration import AIConfig


def test_synthetic_diagnostic(tmp_path, monkeypatch):
    config = AIConfig(True, "claude", "mock", 30, 12000, 4096)
    monkeypatch.setattr(ci_diagnostic.AIConfig, "load", lambda: config)

    def provider(cfg):
        def complete(instructions, text):
            if cfg.max_output_tokens == 64:
                return "AI_OK"
            assert "CI_SYNTHETIC_001" not in text
            return json.dumps(
                [
                    dict(
                        case=1,
                        category="unknown",
                        title="Synthetic",
                        hypothesis="Intentional failure",
                        investigation="Review diagnostic",
                    )
                ]
            )

        return SimpleNamespace(config=cfg, complete=complete, usage={})

    monkeypatch.setattr(ci_diagnostic, "create_provider", provider)
    assert ci_diagnostic.run(tmp_path) == 0
    assert json.loads((tmp_path / "status.json").read_text())["analysis"] == "passed"


def test_disabled_diagnostic(tmp_path, monkeypatch):
    monkeypatch.setattr(
        ci_diagnostic.AIConfig, "load", lambda: AIConfig(False, "claude", "mock", 30, 12000, 4096)
    )
    assert ci_diagnostic.run(tmp_path) == 1
    assert json.loads((tmp_path / "status.json").read_text())["connectivity"] == "pending"
