"""Parallel runs write to the log file that Logger.init chose."""
import logging

import pytest

from spyswat.logger import Logger


@pytest.fixture
def fresh_logger(monkeypatch):
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    monkeypatch.setattr(Logger, "_initialized", False)
    monkeypatch.setattr(Logger, "_log_path", None, raising=False)
    yield
    Logger.stop_listener()
    for handler in set(root.handlers) - set(handlers):
        root.removeHandler(handler)
        handler.close()
    root.setLevel(level)


@pytest.mark.parametrize("log_dir, expected", [("logs", "start/logs"), ("{tmp}/chosen", "chosen")])
def test_parallel_runs_use_the_chosen_log_file(fresh_logger, tmp_path, monkeypatch, log_dir, expected):
    for name in ("start", "elsewhere"):
        (tmp_path / name).mkdir()
    monkeypatch.chdir(tmp_path / "start")
    Logger.init(log_dir=log_dir.format(tmp=tmp_path))
    monkeypatch.chdir(tmp_path / "elsewhere")
    record = {"name": "worker", "levelno": logging.INFO, "levelname": "INFO", "msg": "hello from a worker"}
    Logger.init_queue_listener().put(logging.makeLogRecord(record))
    Logger.stop_listener()
    assert "hello from a worker" in (tmp_path / expected / "run.log").read_text(encoding="utf-8")
    assert list((tmp_path / "elsewhere").iterdir()) == []
