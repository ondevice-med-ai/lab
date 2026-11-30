"""Lifecycle failure checks without a model, GPU, or network server."""

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from omai.runtime import llamacpp as rt


@pytest.mark.parametrize("failure", ["exit", "timeout", "interrupt", "spawn"])
def test_server_start_failure_cleans_up(tmp_path, monkeypatch, failure):
    proc = MagicMock(pid=12345, returncode=1)
    proc.poll.return_value = 1 if failure == "exit" else None
    sampler = MagicMock()
    sampler.start.return_value = sampler
    monkeypatch.setattr(rt, "RssSampler", lambda pid: sampler)
    popen = MagicMock(return_value=proc)
    if failure == "spawn":
        popen.side_effect = OSError("cannot spawn")
    monkeypatch.setattr(rt.subprocess, "Popen", popen)
    monkeypatch.setattr(rt.urllib.request, "urlopen", MagicMock(side_effect=KeyboardInterrupt))
    cfg = rt.ServerConfig(Path("server"), Path("model"), load_timeout_s=0 if failure == "timeout" else 10)
    server = rt.LlamaServer(cfg, tmp_path / "server.log")
    error = {"exit": RuntimeError, "timeout": TimeoutError, "interrupt": KeyboardInterrupt, "spawn": OSError}
    with pytest.raises(error[failure]):
        with server:
            pytest.fail("must not enter")
    assert popen.call_args.kwargs["stdout"].closed
    if failure != "spawn":
        sampler.stop.assert_called_once()
    if failure in ("timeout", "interrupt"):
        proc.terminate.assert_called_once()
        proc.wait.assert_called_once()


def test_stop_waits_after_kill(tmp_path):
    server = rt.LlamaServer(rt.ServerConfig(Path("server"), Path("model")), tmp_path / "log")
    server.proc = MagicMock()
    server.proc.poll.return_value = None
    server.proc.wait.side_effect = [rt.subprocess.TimeoutExpired("server", 20), 0]
    server.stop()
    server.proc.kill.assert_called_once()
    assert server.proc.wait.call_count == 2


def test_sampler_stop_before_start_is_safe():
    import os

    sampler = rt.TreeRssSampler([os.getpid()])
    sampler.stop()
    assert not sampler._thread.is_alive()
