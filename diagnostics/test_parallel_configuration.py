from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from utils.parallel_execution_manager import ParallelExecutionManager


def make_config():
    return SimpleNamespace(
        option=SimpleNamespace(numprocesses=None, tx=[], dist="no"),
        pluginmanager=Mock(hasplugin=Mock(return_value=True)),
    )


def test_parallel_explicit_worker_specs(monkeypatch):
    monkeypatch.setattr(ParallelExecutionManager, "is_enabled", lambda: True)
    monkeypatch.setattr(ParallelExecutionManager, "get_worker_count", lambda: 2)
    monkeypatch.setattr(ParallelExecutionManager, "get_device_selection", lambda: "manual")
    config = make_config()
    ParallelExecutionManager.configure_pytest(config)
    assert config.option.tx == ["popen", "popen"]
    assert config.option.numprocesses == 2
    assert config.option.dist == "load"
    assert config.option.maxworkerrestart == 0


def test_sequential_no_workers(monkeypatch):
    monkeypatch.setattr(ParallelExecutionManager, "is_enabled", lambda: False)
    config = make_config()
    ParallelExecutionManager.configure_pytest(config)
    assert config.option.numprocesses == 0
    assert config.option.tx == []


def test_worker_configuration_not_overwritten():
    config = make_config()
    config.workerinput = {"appiumfw_assignment": {"device_id": "demo", "ports": {}}}
    ParallelExecutionManager.configure_pytest(config)
    assert config.option.numprocesses is None
    assert config.workerinput["appiumfw_assignment"]["device_id"] == "demo"


def test_native_worker_option_rejected(monkeypatch):
    monkeypatch.setattr(ParallelExecutionManager, "is_enabled", lambda: True)
    config = make_config()
    config.option.numprocesses = 2
    with pytest.raises(ValueError, match="native -n"):
        ParallelExecutionManager.configure_pytest(config)
