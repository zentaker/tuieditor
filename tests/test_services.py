import asyncio
import os
import subprocess
import sys
from pathlib import Path

import pytest

from gribo_dev.config import Settings
from gribo_dev.files import Document, MAX_FILE_BYTES, project_path
from gribo_dev.process import Runner
from gribo_dev.projects import clone_args


def test_settings_persist_and_parameterize(tmp_path):
    path = tmp_path / "config" / "settings.db"
    settings = Settings(path)
    settings.set("';DROP TABLE settings;--", "á teléfono")
    settings.close()
    settings = Settings(path)
    assert settings.get("';DROP TABLE settings;--") == "á teléfono"
    assert settings.get("missing", "default") == "default"
    settings.close()


def test_atomic_save_preserves_newlines_permissions_and_external_changes(tmp_path):
    path = tmp_path / "main.py"
    path.write_bytes(b"print(1)\r\n")
    doc = Document.open(path)
    assert doc.text == "print(1)\n"
    doc.save("print('hola')\n")
    assert path.read_bytes() == b"print('hola')\r\n"
    path.write_text("external", encoding="utf-8")
    with pytest.raises(ValueError, match="fuera"):
        doc.save("overwrite")
    assert path.read_text() == "external"
    assert not list(tmp_path.glob(".gribo-*"))


@pytest.mark.parametrize("data", [b"a\0b", b"\xff", b"a" * (MAX_FILE_BYTES + 1)])
def test_reject_unsupported_files(tmp_path, data):
    path = tmp_path / "bad"
    path.write_bytes(data)
    with pytest.raises((ValueError, UnicodeError)):
        Document.open(path)


def test_containment_and_clone_validation(tmp_path):
    with pytest.raises(ValueError):
        project_path(tmp_path, "../outside")
    assert clone_args("zentaker/gribo-dev", tmp_path / "new") == [
        "git", "clone", "--", "https://github.com/zentaker/gribo-dev.git", str(tmp_path / "new")]
    for source in ["--upload-pack=evil", "file:///tmp/repo", "; echo bad"]:
        with pytest.raises(ValueError):
            clone_args(source, tmp_path / "new")
    with pytest.raises(ValueError):
        clone_args("a/b", tmp_path)


async def test_runner_stream_stdin_exit_and_concurrent_guard(tmp_path):
    runner = Runner()
    chunks = []
    task = asyncio.create_task(runner.run([
        sys.executable, "-u", "-c", "print('ready', flush=True); print(input()); raise SystemExit(7)"], tmp_path, chunks.append))
    for _ in range(200):
        if "ready" in "".join(chunks):
            break
        await asyncio.sleep(.01)
    assert "ready" in "".join(chunks)
    with pytest.raises(RuntimeError):
        await runner.run([sys.executable, "-V"], tmp_path, chunks.append)
    await runner.send("teléfono")
    assert await asyncio.wait_for(task, 10) == 7
    assert "teléfono" in "".join(chunks)
    assert not runner.busy


async def test_runner_stop_and_spawn_failure(tmp_path):
    runner = Runner()
    with pytest.raises(OSError):
        await runner.run(["gribo-nonexistent-program"], tmp_path, lambda _: None)
    assert not runner.busy
    task = asyncio.create_task(runner.run([sys.executable, "-c", "import time; time.sleep(60)"], tmp_path, lambda _: None))
    for _ in range(200):
        if runner.process:
            break
        await asyncio.sleep(.01)
    await runner.stop()
    await asyncio.wait_for(task, 10)
    assert not runner.busy


@pytest.mark.skipif(os.name != "posix", reason="POSIX process groups")
async def test_runner_kills_child_group(tmp_path):
    runner = Runner()
    chunks = []
    task = asyncio.create_task(runner.run([
        sys.executable, "-u", "-c",
        "import subprocess,sys,time; p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)']); print(p.pid,flush=True); time.sleep(60)"
    ], tmp_path, chunks.append))
    for _ in range(200):
        if chunks:
            break
        await asyncio.sleep(.01)
    assert chunks
    child = int("".join(chunks).strip())
    await runner.stop()
    await asyncio.wait_for(task, 5)
    # A killed child can remain a zombie until reaped by PID 1 in a container.
    for _ in range(200):
        try:
            os.kill(child, 0)
        except ProcessLookupError:
            break
        stat_path = Path(f"/proc/{child}/stat")
        if stat_path.exists() and stat_path.read_text().split(")", 1)[1].split()[0] == "Z":
            break
        await asyncio.sleep(.01)
    else:
        pytest.fail("El proceso hijo sigue activo después de cancelar el grupo")


def test_git_local_round_trip(tmp_path):
    repo = tmp_path / "source"
    repo.mkdir()
    def git(*args, cwd=repo):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout
    git("init")
    git("config", "user.name", "GRIBO Test")
    git("config", "user.email", "test@example.invalid")
    (repo / "hello.py").write_text("print('hola')\n")
    git("add", ".")
    git("commit", "-m", "initial")
    git("clone", str(repo), str(tmp_path / "clone"), cwd=tmp_path)
    assert (tmp_path / "clone" / "hello.py").read_text() == "print('hola')\n"
    assert not git("status", "--porcelain")
