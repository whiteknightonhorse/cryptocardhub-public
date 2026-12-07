"""T-CCH-ENGINE-05 — the hourly deploy does not start while a tick holds tick.lock.

Drives the real scripts/deploy.sh against a fixture ROOT. The "build command" is
a stub python at $ROOT/video-generator/venv/bin/python (deploy step 0), the first
thing deploy runs after the lock check. Fake python3/pnpm on PATH keep the EXIT
trap from sending a real Telegram alert and the run from going any further.
"""
from __future__ import annotations

import os
import subprocess
import time
from pathlib import Path

DEPLOY = Path(__file__).resolve().parents[1] / "deploy.sh"


def _fixture(tmp_path: Path):
    root = tmp_path / "root"
    pybin = root / "video-generator" / "venv" / "bin" / "python"
    pybin.parent.mkdir(parents=True)
    started = tmp_path / "build-started"
    pybin.write_text(f"#!/bin/sh\ntouch {started}\nsleep 3\nexit 1\n")
    pybin.chmod(0o755)
    (root / "seo-site").mkdir()
    bindir = tmp_path / "bin"
    bindir.mkdir()
    for n in ("python3", "pnpm"):
        (bindir / n).write_text("#!/bin/sh\nexit 1\n")
        (bindir / n).chmod(0o755)
    lock = tmp_path / "tick.lock"
    lock.write_text("")
    os.utime(lock, (1_000_000_000, 1_000_000_000))
    env = {
        **os.environ,
        "ROOT": str(root),
        "HOME": str(tmp_path),
        "PATH": f"{bindir}:{os.environ['PATH']}",
        "DEPLOY_TICK_LOCK": str(lock),
        "SEO_BUILD_LOCK": str(tmp_path / "seo-build.lock"),
    }
    env.pop("DEPLOY_FORCE", None)
    return env, lock, started


def _mtime(p: Path) -> int:
    return p.stat().st_mtime_ns


def test_lock_held_skips_and_never_builds(tmp_path):
    env, lock, started = _fixture(tmp_path)
    before = _mtime(lock)
    holder = subprocess.Popen(["flock", "-n", str(lock), "sleep", "30"])
    try:
        time.sleep(0.5)
        r = subprocess.run(["bash", str(DEPLOY)], env={**env, "DEPLOY_WAIT_S": "1"}, capture_output=True, text=True)
    finally:
        holder.kill()
        holder.wait()
    assert r.returncode == 0, r.stderr
    assert "deploy skipped: tick running" in r.stdout
    assert not started.exists()
    assert _mtime(lock) == before


def test_lock_free_builds_and_holds_lock_meanwhile(tmp_path):
    env, lock, started = _fixture(tmp_path)
    before = _mtime(lock)
    p = subprocess.Popen(["bash", str(DEPLOY)], env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    for _ in range(50):
        if started.exists():
            break
        time.sleep(0.1)
    assert started.exists(), "build command was not started"
    second = subprocess.run(["flock", "-n", str(lock), "true"])
    assert second.returncode != 0, "deploy does not hold the tick lock while running"
    out, _ = p.communicate()
    assert "deploy skipped" not in out
    assert _mtime(lock) == before


def test_force_skips_lock_check_and_logs_it(tmp_path):
    env, lock, started = _fixture(tmp_path)
    holder = subprocess.Popen(["flock", "-n", str(lock), "sleep", "30"])
    try:
        time.sleep(0.5)
        r = subprocess.run(["bash", str(DEPLOY)], env={**env, "DEPLOY_FORCE": "1"},
                           capture_output=True, text=True)
    finally:
        holder.kill()
        holder.wait()
    assert "DEPLOY_FORCE=1" in r.stdout
    assert started.exists()


# ---- T-CCH-ENGINE-06: the deploy waits in line instead of skipping ----------

def _wait_for(path: Path, secs: float) -> bool:
    end = time.time() + secs
    while time.time() < end:
        if path.exists():
            return True
        time.sleep(0.05)
    return False


def test_waits_for_release_then_builds_within_2s(tmp_path):
    env, lock, started = _fixture(tmp_path)
    before = _mtime(lock)
    holder = subprocess.Popen(["flock", "-n", str(lock), "sleep", "2"])
    time.sleep(0.3)
    p = subprocess.Popen(["bash", str(DEPLOY)], env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    holder.wait()
    released = time.time()
    assert _wait_for(started, 2), "build did not start after the tick released"
    assert time.time() - released < 2
    assert subprocess.run(["flock", "-n", str(lock), "true"]).returncode != 0
    out, _ = p.communicate()
    assert "deploy waiting: tick running" in out
    assert "deploy started after wait" in out
    assert _mtime(lock) == before


def test_wait_expires_skips_without_build(tmp_path):
    env, lock, started = _fixture(tmp_path)
    before = _mtime(lock)
    holder = subprocess.Popen(["flock", "-n", str(lock), "sleep", "30"])
    try:
        time.sleep(0.3)
        r = subprocess.run(["bash", str(DEPLOY)], env={**env, "DEPLOY_WAIT_S": "1"},
                           capture_output=True, text=True)
    finally:
        holder.kill()
        holder.wait()
    assert r.returncode == 0, r.stderr
    assert "deploy skipped: tick running (waited" in r.stdout
    assert not started.exists()
    assert _mtime(lock) == before


def test_second_instance_while_first_waits_skips(tmp_path):
    env, lock, started = _fixture(tmp_path)
    holder = subprocess.Popen(["flock", "-n", str(lock), "sleep", "30"])
    first = None
    try:
        time.sleep(0.3)
        first = subprocess.Popen(["bash", str(DEPLOY)], env={**env, "DEPLOY_WAIT_S": "5"},
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        time.sleep(1)
        r = subprocess.run(["bash", str(DEPLOY)], env=env, capture_output=True, text=True)
    finally:
        holder.kill()
        holder.wait()
        if first:
            first.communicate()
    assert r.returncode == 0, r.stderr
    assert "deploy skipped: another deploy is waiting or running" in r.stdout


def test_lock_free_has_no_waiting_line(tmp_path):
    env, lock, started = _fixture(tmp_path)
    r = subprocess.run(["bash", str(DEPLOY)], env=env, capture_output=True, text=True)
    assert started.exists()
    assert "deploy waiting" not in r.stdout
