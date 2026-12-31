import subprocess
import sys

import pytest

from channelcrew_core import notify as notify_module
from channelcrew_core.locks import Busy, lock

CHILD = """
import sys
from channelcrew_core.config import load_config
from channelcrew_core.locks import Busy, lock
try:
    with lock(load_config(sys.argv[1]), "publish"):
        print("free")
except Busy:
    print("busy")
"""


def other_program(cfg):
    return subprocess.run([sys.executable, "-c", CHILD, cfg["_root"]], capture_output=True, text=True,
                          check=True).stdout.strip()


def test_lock_blocks_another_program_then_frees(cfg):
    with lock(cfg, "publish"):
        assert other_program(cfg) == "busy"
        with lock(cfg, "something-else"):
            pass
    assert other_program(cfg) == "free"


def test_lock_is_freed_after_an_error(cfg):
    with pytest.raises(KeyError):
        with lock(cfg, "publish"):
            raise KeyError
    with lock(cfg, "publish"):
        pass


def test_missing_notifier_is_not_an_error(monkeypatch):
    def missing(*args, **kwargs):
        raise FileNotFoundError
    monkeypatch.setattr(notify_module.subprocess, "run", missing)
    monkeypatch.setattr(notify_module.subprocess, "Popen", missing)
    assert notify_module.notify("title", "body") is False
