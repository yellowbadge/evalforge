# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Bounded execution for the regular-expression rule (RR-03; docs/REGEX_REVIEW.md option 2).

Python's ``re`` cannot be interrupted from another thread, so a thread timeout leaves the match
running. Each search here runs in a child interpreter (``evalforge._regex_worker``). The caller
gets a deadline. Every wait inside ``search`` is bounded by that deadline: waiting for the shared
child (lock), starting or writing to the child, and waiting for its answer. On timeout or any
protocol or worker failure the child is killed and the outcome is ``TIMEOUT`` or ``FAILED``. Neither
is a match; the caller must turn both into an ERROR result.

Precise timeout scope (see ``docs/REGEX_REVIEW.md`` §6):

- Covered by the deadline: waiting for the shared child, child start-up, sending the request, and
  waiting for the answer. The deadline is measured from the call to ``search``.
- Not covered by the deadline: the kill-and-reap that follows a timeout. ``kill`` makes three waits,
  each bounded by ``_TEARDOWN_SECONDS``: the child reap, the writer thread and the reader thread. A
  call can therefore return up to about ``3 * _TEARDOWN_SECONDS`` after its deadline in the worst
  case. In the tests this is milliseconds.
- Not covered: starting the child (``subprocess.Popen`` returns after the OS has executed it); it is
  not timed against the deadline. Measured cold start including spawn is about 42 ms.
- Not a sandbox: the child is not limited in memory, file system or network. The deadline limits
  how long the caller waits and how long the child lives; it does not limit what the child reads.

Only the standard library is used. The child is started with ``-P`` and ``PYTHONPATH`` set to the
package root, so it does not import from the current directory. One child serves one request at a
time; calls are serialised by a lock.
"""

from __future__ import annotations

import atexit
import enum
import json
import os
import queue
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import IO, Final

from evalforge import limits

WORKER_MODULE: Final = "evalforge._regex_worker"
_PACKAGE_ROOT: Final = str(Path(__file__).resolve().parents[1])
_TEARDOWN_SECONDS: Final = 2.0
# Longest answer accepted from the child, in characters. A real answer is about 30 characters.
MAX_ANSWER_CHARS: Final = 4096
_OVERSIZE: Final = object()
_MAX_CALLER_TIMEOUT: Final = 60.0


class SearchKind(enum.Enum):
    MATCH = "match"
    NO_MATCH = "no_match"
    TIMEOUT = "timeout"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class SearchOutcome:
    kind: SearchKind
    detail: str = ""


class _Worker:
    """One child interpreter that answers one request at a time."""

    def __init__(self) -> None:
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join(
            part for part in (_PACKAGE_ROOT, env.get("PYTHONPATH", "")) if part
        )
        self._proc = subprocess.Popen(
            [sys.executable, "-P", "-m", WORKER_MODULE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env=env,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._lines: queue.Queue[object] = queue.Queue()
        self._reader = threading.Thread(target=self._pump, name="evalforge-regex", daemon=True)
        self._writer: threading.Thread | None = None
        self._reader.start()

    @property
    def pid(self) -> int:
        return self._proc.pid

    def _pump(self) -> None:
        """Read answers line by line, never more than ``MAX_ANSWER_CHARS`` at a time."""
        stdout: IO[str] | None = self._proc.stdout
        try:
            while stdout is not None:
                line = stdout.readline(MAX_ANSWER_CHARS + 1)
                if line == "":
                    break
                if len(line) > MAX_ANSWER_CHARS and not line.endswith("\n"):
                    self._lines.put(_OVERSIZE)
                    break
                self._lines.put(line)
        except (OSError, ValueError):
            pass
        finally:
            self._lines.put(None)

    def exited(self) -> bool:
        return self._proc.poll() is not None

    def request(self, line: str, deadline: float) -> SearchOutcome:
        """Send one protocol line and wait for the answer, no later than ``deadline``.

        The write runs in its own thread so that a child which stops reading cannot block the
        caller past the deadline. The caller kills the child on any outcome other than a match.
        """
        failures: list[BaseException] = []
        stdin = self._proc.stdin
        if stdin is None:  # pragma: no cover - guaranteed by Popen arguments
            return SearchOutcome(SearchKind.FAILED, "no input pipe")

        def _send() -> None:
            try:
                stdin.write(line)
                stdin.flush()
            except (OSError, ValueError) as exc:
                failures.append(exc)

        self._writer = threading.Thread(target=_send, name="evalforge-regex-write", daemon=True)
        self._writer.start()
        self._writer.join(max(0.0, deadline - time.monotonic()))
        if self._writer.is_alive():
            return SearchOutcome(SearchKind.TIMEOUT, "the request could not be sent in time")
        if failures:
            return SearchOutcome(
                SearchKind.FAILED, f"could not send request: {type(failures[0]).__name__}"
            )
        try:
            answer = self._lines.get(timeout=max(0.0, deadline - time.monotonic()))
        except queue.Empty:
            return SearchOutcome(SearchKind.TIMEOUT, "the regular expression did not finish")
        if answer is None:
            return SearchOutcome(SearchKind.FAILED, "the worker exited")
        if answer is _OVERSIZE:
            return SearchOutcome(SearchKind.FAILED, "the worker's answer was too long")
        if not isinstance(answer, str):  # pragma: no cover - the queue holds only str/None/marker
            return SearchOutcome(SearchKind.FAILED, "the worker sent a malformed answer")
        return _parse_answer(answer)

    def kill(self) -> None:
        """Kill the child, reap it, and release its pipes. Safe to call more than once.

        Every wait here is bounded by ``_TEARDOWN_SECONDS``. Nothing is closed while a writer thread
        may still be inside ``write``: the child's death ends that write with an error first.
        """
        if self._proc.poll() is None:
            self._proc.kill()
        try:
            self._proc.wait(timeout=_TEARDOWN_SECONDS)
        except (
            subprocess.TimeoutExpired
        ):  # pragma: no cover - kill is not ignored on supported OSes
            pass
        if self._writer is not None:
            self._writer.join(timeout=_TEARDOWN_SECONDS)
        self._reader.join(timeout=_TEARDOWN_SECONDS)
        for pipe in (self._proc.stdin, self._proc.stdout):
            if pipe is not None and not (self._writer is not None and self._writer.is_alive()):
                try:
                    pipe.close()
                except (OSError, ValueError):
                    pass


def _parse_answer(answer: str) -> SearchOutcome:
    try:
        payload = json.loads(answer)
    except ValueError:
        return SearchOutcome(SearchKind.FAILED, "the worker sent a malformed answer")
    if not isinstance(payload, dict):
        return SearchOutcome(SearchKind.FAILED, "the worker sent a malformed answer")
    if payload.get("ok") is not True:
        return SearchOutcome(SearchKind.FAILED, str(payload.get("error", "worker error"))[:200])
    matched = payload.get("match")
    if not isinstance(matched, bool):
        return SearchOutcome(SearchKind.FAILED, "the worker sent a malformed answer")
    return SearchOutcome(SearchKind.MATCH if matched else SearchKind.NO_MATCH)


def encode_request(pattern: str, text: str) -> str:
    """One request line. JSON escapes newlines, so each request is exactly one line."""
    return json.dumps({"p": pattern, "t": text}) + "\n"


_lock: Final = threading.Lock()
_current: _Worker | None = None


def search(pattern: str, text: str, timeout: float = limits.REGEX_TIMEOUT_SECONDS) -> SearchOutcome:
    """Return whether ``pattern`` is found in ``text``, within ``timeout`` seconds of this call.

    Any outcome other than MATCH or NO_MATCH has already stopped the child. An invalid timeout is a
    FAILED outcome, not an exception, so the caller always gets an ERROR result to report.
    """
    global _current
    if not (isinstance(timeout, (int, float)) and 0 < timeout <= _MAX_CALLER_TIMEOUT):
        return SearchOutcome(SearchKind.FAILED, "invalid deadline")
    deadline = time.monotonic() + timeout
    if not _lock.acquire(timeout=max(0.0, deadline - time.monotonic())):
        return SearchOutcome(SearchKind.TIMEOUT, "another regular-expression check is running")
    try:
        if _current is None or _current.exited():
            _current = _Worker()
        outcome = _current.request(encode_request(pattern, text), deadline)
        if outcome.kind in (SearchKind.TIMEOUT, SearchKind.FAILED):
            _current.kill()
            _current = None
        return outcome
    except OSError as exc:
        if _current is not None:
            _current.kill()
        _current = None
        return SearchOutcome(SearchKind.FAILED, f"could not start the worker: {type(exc).__name__}")
    finally:
        _lock.release()


def close() -> None:
    """Kill the shared child if one is running. Waits at most ``_TEARDOWN_SECONDS`` for the lock.

    If the lock is held by a call that has not finished, the child is left to exit by itself: it
    reads stdin until EOF, and EOF arrives when this process exits.
    """
    global _current
    if not _lock.acquire(timeout=_TEARDOWN_SECONDS):
        return
    try:
        if _current is not None:
            _current.kill()
            _current = None
    finally:
        _lock.release()


atexit.register(close)
