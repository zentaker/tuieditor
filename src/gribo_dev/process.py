"""Nonblocking command execution, streamed output, stdin, process-group cleanup."""
import asyncio
import codecs
import os
import signal
from collections.abc import Callable, Sequence
from pathlib import Path


class Runner:
    def __init__(self):
        self.process: asyncio.subprocess.Process | None = None
        self.busy = False

    async def run(self, command: str | Sequence[str], cwd: Path, output: Callable[[str], None]) -> int:
        if self.busy:
            raise RuntimeError("Ya hay un comando en ejecución.")
        self.busy = True
        try:
            kwargs = dict(cwd=cwd, stdin=asyncio.subprocess.PIPE,
                          stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
                          start_new_session=os.name == "posix")
            if isinstance(command, str):
                self.process = await asyncio.create_subprocess_shell(command, **kwargs)
            else:
                self.process = await asyncio.create_subprocess_exec(*command, **kwargs)
            decoder = codecs.getincrementaldecoder("utf-8")("replace")
            while chunk := await self.process.stdout.read(4096):
                output(decoder.decode(chunk))
            output(decoder.decode(b"", final=True))
            return await self.process.wait()
        finally:
            if self.process:
                await self.stop()
            self.process = None
            self.busy = False

    async def send(self, text: str) -> None:
        if not self.process or self.process.returncode is not None or not self.process.stdin:
            raise RuntimeError("No hay proceso con entrada disponible.")
        self.process.stdin.write((text + "\n").encode())
        await self.process.stdin.drain()

    async def stop(self) -> None:
        process = self.process
        if not process:
            return
        if os.name == "posix":
            # Also kill children if the shell has already exited.
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        elif process.returncode is None:
            killer = await asyncio.create_subprocess_exec(
                "taskkill", "/PID", str(process.pid), "/T", "/F",
                stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
            await killer.wait()
        await process.wait()
