import base64
import logging
from pathlib import Path
from unittest.mock import Mock

import pytest

from config.config_reader import config
from utils import artifact_manager, logger, recording_manager


@pytest.mark.parametrize("app,stale", [("cashify", "proverbial"), ("proverbial", "cashify")])
def test_evidence_paths(tmp_path, monkeypatch, app, stale):
    original = config.config
    monkeypatch.setenv("APPLICATION", stale)
    for module in (artifact_manager, logger, recording_manager):
        monkeypatch.setattr(module, "PROJECT_ROOT", tmp_path)
    try:
        config.load_configuration(application=app)
        driver = Mock(page_source="<hierarchy/>")
        driver.save_screenshot.side_effect = lambda path: Path(path).write_bytes(b"test") > 0
        manager = artifact_manager.ArtifactManager
        assert manager.capture_screenshot(driver, "failure").parent == (
            tmp_path / "screenshots" / app / "failures"
        )
        assert (
            manager.capture_final_screenshot(driver, "test").parent
            == tmp_path / "screenshots" / app / "success"
        )
        assert (
            manager.capture_page_source(driver, "test").parent
            == tmp_path / "reports" / app / "page_sources"
        )
        recorder = recording_manager.RecordingManager(driver, "test")
        for failed, status in ((True, "failures"), (False, "success")):
            assert (
                recorder.save_recording(base64.b64encode(b"test"), failed).parent
                == tmp_path / "recordings" / app / status
            )
    finally:
        config.config = original


def test_logger_runtime_path(tmp_path, monkeypatch):
    original = config.config
    monkeypatch.setattr(logger, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(logger, "_file_logging_enabled", False)
    log = logger.get_logger("EvidenceIsolationDiagnostic")
    try:
        config.load_configuration(application="proverbial")
        assert not list(tmp_path.rglob("*.log"))
        for app in ("cashify", "proverbial"):
            config.load_configuration(application=app)
            logger._configure_file_handler(log, "INFO")
            log.warning("selected %s", app)
            handlers = [h for h in log.handlers if isinstance(h, logging.FileHandler)]
            assert len(handlers) == 1
            assert Path(handlers[0].baseFilename).parent == tmp_path / "logs" / app
            assert f"selected {app}" in Path(handlers[0].baseFilename).read_text()
    finally:
        for handler in list(log.handlers):
            log.removeHandler(handler)
            handler.close()
        config.config = original
