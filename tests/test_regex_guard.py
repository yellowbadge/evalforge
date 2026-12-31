# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Bounded regex execution (RR-03; docs/REGEX_REVIEW.md §6).

Timing assertions check bounds, not speed: a timed-out call returns no later than its deadline plus
the teardown allowance, and the child is gone afterwards. The catastrophic pattern is deliberately
unguarded, because ``RuleBased`` does not run the configuration check on direct construction.
"""

from __future__ import annotations

import math
import re
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from evalforge import _regex_worker, limits, regex_guard
from evalforge.evaluators.base import apply_evaluator
from evalforge.evaluators.builtin import RuleBased
from evalforge.models import Case, EvaluatorResult
from evalforge.regex_guard import SearchKind, _Worker
from evalforge.status import Status

CATASTROPHIC = "(a|aa)+$"  # overlapping alternation in a repeat: exponential on "aaaa...!"
CATASTROPHIC_TEXT = "a" * 40 + "!"
SHORT_DEADLINE = 0.3
# Teardown allowance: at most two bounded waits (kill, reap) plus scheduling slack.
SLACK = regex_guard._TEARDOWN_SECONDS * 2 + 1.0


@pytest.fixture(autouse=True)
def _fresh_guard() -> Iterator[None]:
    regex_guard.close()
    yield
    regex_guard.close()


def _evaluate(evaluator: RuleBased, output: str) -> EvaluatorResult:
    return apply_evaluator(evaluator, Case(id="c1", input={"q": "x"}), output, 1.0)


def _request(worker: _Worker, line: str, timeout: float) -> object:
    return worker.request(line, time.monotonic() + timeout)


def _use_fake_worker(
    monkeypatch: pytest.MonkeyPatch, directory: Path, name: str, body: str
) -> None:
    """Point the guard at a synthetic worker module that is found via PYTHONPATH only."""
    (directory / f"{name}.py").write_text(body, encoding="utf-8")
    monkeypatch.setattr(regex_guard, "_PACKAGE_ROOT", str(directory))
    monkeypatch.setattr(regex_guard, "WORKER_MODULE", name)


# --- in-process logic of the worker (covers the answer code the child runs) -------------------


def test_worker_answer_logic_for_each_request_shape() -> None:
    cache: dict[str, re.Pattern[str]] = {}
    assert _regex_worker._answer('{"p": "^a", "t": "abc"}\n', cache) == {"ok": True, "match": True}
    assert _regex_worker._answer('{"p": "^z", "t": "abc"}\n', cache) == {"ok": True, "match": False}
    assert _regex_worker._answer("not json\n", cache) == {"ok": False, "error": "malformed request"}
    assert _regex_worker._answer("[1]\n", cache) == {"ok": False, "error": "malformed request"}
    assert _regex_worker._answer('{"p": 1, "t": "x"}\n', cache) == {
        "ok": False,
        "error": "malformed request",
    }
    assert _regex_worker._answer('{"p": "(", "t": "x"}\n', cache) == {
        "ok": False,
        "error": "invalid regular expression",
    }


def test_worker_cache_is_bounded() -> None:
    cache: dict[str, re.Pattern[str]] = {}
    for index in range(_regex_worker._CACHE_LIMIT + 5):
        _regex_worker._answer(f'{{"p": "x{index}", "t": "x"}}\n', cache)
    assert len(cache) <= _regex_worker._CACHE_LIMIT


# --- normal matches and non-matches ------------------------------------------------------------

NORMAL_CASES: list[tuple[str, str]] = [
    (r"^hello", "hello world"),
    (r"^hello", "bye hello"),
    (r"\d+$", "order 42"),
    (r"caf\u00e9", "caf\u00e9 au lait"),
    (r"^line two$", "line one\nline two"),
    (r"[\u4e00-\u9fff]", "plain ascii only"),
    (r"^$", ""),
    (r"\U0001F600", "smile \U0001f600"),
]


@pytest.mark.parametrize(("pattern", "text"), NORMAL_CASES)
def test_guard_agrees_with_in_process_re_on_normal_inputs(pattern: str, text: str) -> None:
    expected = re.search(pattern, text) is not None
    outcome = regex_guard.search(pattern, text)
    assert outcome.kind is (SearchKind.MATCH if expected else SearchKind.NO_MATCH)


def test_repeated_requests_reuse_one_child_and_stay_correct() -> None:
    assert regex_guard.search(r"^a", "abc").kind is SearchKind.MATCH
    shared = regex_guard._current
    assert shared is not None
    for index in range(300):
        expected = SearchKind.MATCH if index % 2 else SearchKind.NO_MATCH
        text = f"a{index}" if index % 2 else f"x{index}"
        assert regex_guard.search(r"^a", text).kind is expected
    assert regex_guard._current is shared


# --- timeout, cleanup and recovery -------------------------------------------------------------


def test_catastrophic_match_times_out_within_bounds_and_the_child_is_killed() -> None:
    worker = _Worker()
    start = time.monotonic()
    try:
        outcome = _request(
            worker, regex_guard.encode_request(CATASTROPHIC, CATASTROPHIC_TEXT), SHORT_DEADLINE
        )
        elapsed = time.monotonic() - start
        assert outcome.kind is SearchKind.TIMEOUT  # type: ignore[attr-defined]
        assert SHORT_DEADLINE * 0.9 <= elapsed <= SHORT_DEADLINE + SLACK
        worker.kill()
        assert worker.exited()
    finally:
        worker.kill()


def test_shared_guard_discards_a_timed_out_child_and_recovers() -> None:
    assert (
        regex_guard.search(CATASTROPHIC, CATASTROPHIC_TEXT, SHORT_DEADLINE).kind
        is SearchKind.TIMEOUT
    )
    assert regex_guard._current is None
    assert regex_guard.search(r"^ok$", "ok").kind is SearchKind.MATCH


def test_close_terminates_the_shared_child() -> None:
    assert regex_guard.search(r"x", "x").kind is SearchKind.MATCH
    worker = regex_guard._current
    assert worker is not None and not worker.exited()
    regex_guard.close()
    assert regex_guard._current is None
    assert worker.exited()


# --- malformed input and worker failures (all fail-safe, never a match) ------------------------


@pytest.mark.parametrize(
    "line",
    [
        "not json at all\n",
        "[1, 2, 3]\n",
        '{"p": 1, "t": "x"}\n',
        '{"p": "x"}\n',
        '{"p": "(", "t": "x"}\n',  # invalid regex reached the worker directly
    ],
)
def test_malformed_requests_return_failed_not_a_match(line: str) -> None:
    worker = _Worker()
    try:
        assert _request(worker, line, 5.0).kind is SearchKind.FAILED  # type: ignore[attr-defined]
        # The child survives a bad request; the next good request still works.
        assert _request(worker, regex_guard.encode_request("a", "a"), 5.0).kind is SearchKind.MATCH  # type: ignore[attr-defined]
    finally:
        worker.kill()


def test_child_killed_mid_session_gives_failed_and_the_next_call_restarts() -> None:
    worker = _Worker()
    try:
        worker._proc.kill()
        worker._proc.wait()
        assert _request(worker, regex_guard.encode_request("a", "a"), 5.0).kind is SearchKind.FAILED  # type: ignore[attr-defined]
    finally:
        worker.kill()
    assert regex_guard.search("a", "a").kind is SearchKind.MATCH


def test_child_that_cannot_start_the_worker_module_is_failed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(regex_guard, "WORKER_MODULE", "evalforge._no_such_worker")
    outcome = regex_guard.search("a", "a", 5.0)
    assert outcome.kind is SearchKind.FAILED
    assert regex_guard._current is None


def test_interpreter_that_cannot_be_started_is_failed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "executable", "/nonexistent/evalforge-python")
    outcome = regex_guard.search("a", "a", 5.0)
    assert outcome.kind is SearchKind.FAILED
    assert "could not start" in outcome.detail


@pytest.mark.parametrize("bad", [0, -1.0, math.nan, math.inf, "1", None])
def test_invalid_deadline_is_failed_not_an_exception(bad: object) -> None:
    outcome = regex_guard.search("a", "a", bad)  # type: ignore[arg-type]
    assert outcome.kind is SearchKind.FAILED
    assert outcome.detail == "invalid deadline"


def test_child_that_crashes_at_start_up_is_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_fake_worker(monkeypatch, tmp_path, "crash_worker", "raise SystemExit(3)\n")
    start = time.monotonic()
    outcome = regex_guard.search("a", "a", 5.0)
    assert outcome.kind is SearchKind.FAILED
    assert time.monotonic() - start < 5.0 + SLACK


def test_child_that_prints_garbage_is_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    body = (
        "import sys, time\n"
        "sys.stdout.write('not an answer\\n'); sys.stdout.flush()\n"
        "time.sleep(60)\n"
    )
    _use_fake_worker(monkeypatch, tmp_path, "garbage_worker", body)
    outcome = regex_guard.search("a", "a", 5.0)
    assert outcome.kind is SearchKind.FAILED
    assert outcome.detail == "the worker sent a malformed answer"


def test_child_that_sends_an_oversized_answer_is_failed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    body = (
        "import sys, time\n"
        "sys.stdout.write('x' * 20000); sys.stdout.flush()\n"  # no newline, longer than the limit
        "time.sleep(60)\n"
    )
    _use_fake_worker(monkeypatch, tmp_path, "oversize_worker", body)
    outcome = regex_guard.search("a", "a", 5.0)
    assert outcome.kind is SearchKind.FAILED
    assert outcome.detail == "the worker's answer was too long"


def test_child_that_never_reads_cannot_block_the_write_past_the_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The child sleeps and never reads stdin. A request larger than the pipe buffer blocks in write.
    _use_fake_worker(monkeypatch, tmp_path, "stuck_worker", "import time\ntime.sleep(120)\n")
    big_text = "a" * 1_100_000
    worker = _Worker()
    start = time.monotonic()
    try:
        outcome = _request(worker, regex_guard.encode_request("a", big_text), SHORT_DEADLINE)
        elapsed = time.monotonic() - start
        assert outcome.kind is SearchKind.TIMEOUT  # type: ignore[attr-defined]
        assert elapsed <= SHORT_DEADLINE + SLACK
        worker.kill()
        assert worker.exited()
    finally:
        worker.kill()


FAILING_WORKERS = {
    "catastrophic": None,
    "stuck_writer": "import time\ntime.sleep(120)\n",
    "crash_at_start": "raise SystemExit(3)\n",
    "garbage": "import sys, time\nsys.stdout.write('x\\n'); sys.stdout.flush()\ntime.sleep(120)\n",
    "oversize": (
        "import sys, time\nsys.stdout.write('x' * 20000); sys.stdout.flush()\ntime.sleep(120)\n"
    ),
}


@pytest.mark.parametrize("scenario", sorted(FAILING_WORKERS))
def test_every_child_created_in_a_failing_call_is_reaped(
    scenario: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No lingering child after a timeout or failure: each child the call created has exited."""
    created: list[_Worker] = []

    class Recording(_Worker):
        def __init__(self) -> None:
            super().__init__()
            created.append(self)

    monkeypatch.setattr(regex_guard, "_Worker", Recording)
    body = FAILING_WORKERS[scenario]
    if body is None:
        outcome = regex_guard.search(CATASTROPHIC, CATASTROPHIC_TEXT, SHORT_DEADLINE)
    else:
        _use_fake_worker(monkeypatch, tmp_path, f"{scenario}_worker", body)
        text = "a" * 1_100_000 if scenario == "stuck_writer" else "a"
        outcome = regex_guard.search("a", text, SHORT_DEADLINE)
    assert outcome.kind in (SearchKind.TIMEOUT, SearchKind.FAILED)
    assert created, "the call did not start a child"
    assert all(worker.exited() for worker in created)
    assert regex_guard._current is None


def test_a_child_that_never_answers_is_stopped_at_the_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_fake_worker(monkeypatch, tmp_path, "slow_worker", "import time\ntime.sleep(120)\n")
    start = time.monotonic()
    outcome = regex_guard.search("a", "a", SHORT_DEADLINE)
    assert outcome.kind is SearchKind.TIMEOUT
    assert time.monotonic() - start <= SHORT_DEADLINE + SLACK


# --- concurrency: lock contention is bounded too -----------------------------------------------


def test_a_caller_waiting_for_the_shared_child_gives_up_at_its_own_deadline() -> None:
    holder_done = threading.Event()

    def hold() -> None:
        regex_guard.search(CATASTROPHIC, CATASTROPHIC_TEXT, 1.0)
        holder_done.set()

    thread = threading.Thread(target=hold)
    thread.start()
    time.sleep(0.1)  # let the holder take the lock
    start = time.monotonic()
    outcome = regex_guard.search(r"^a", "a", 0.2)
    elapsed = time.monotonic() - start
    thread.join()
    assert outcome.kind is SearchKind.TIMEOUT
    assert "another" in outcome.detail
    assert elapsed <= 0.2 + 0.5


def test_concurrent_callers_get_correct_answers_within_bounds() -> None:
    results: list[tuple[bool, float, bool]] = []
    lock = threading.Lock()

    def worker(seed: int) -> None:
        for index in range(10):
            text = f"row {seed}-{index}"
            expected = index % 2 == 0
            pattern = r"^row \d+-\d+$" if expected else r"^zzz"
            start = time.monotonic()
            outcome = regex_guard.search(pattern, text, 5.0)
            elapsed = time.monotonic() - start
            ok = outcome.kind is (SearchKind.MATCH if expected else SearchKind.NO_MATCH)
            with lock:
                results.append((ok, elapsed, outcome.kind is SearchKind.FAILED))

    threads = [threading.Thread(target=worker, args=(n,)) for n in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(results) == 80
    assert all(ok for ok, _, _ in results)
    assert not any(failed for _, _, failed in results)
    assert max(elapsed for _, elapsed, _ in results) < 5.0


def test_timing_of_a_normal_call_is_far_below_the_deadline() -> None:
    regex_guard.search("a", "a")  # start the child first
    start = time.monotonic()
    for _ in range(200):
        regex_guard.search(r"^hello", "hello world")
    per_call = (time.monotonic() - start) / 200
    assert per_call < limits.REGEX_TIMEOUT_SECONDS / 10


# --- RuleBased integration (fail-safe ERROR results) -------------------------------------------


def test_rule_based_timeout_is_an_error_with_a_marker_not_a_failure() -> None:
    result = _evaluate(RuleBased(name="r", regex=(CATASTROPHIC,)), CATASTROPHIC_TEXT)
    assert result.status is Status.ERROR
    assert result.reason_code == "EVALUATOR_EXCEPTION"
    assert result.details == {"regex_timeout": True}


def test_rule_based_normal_outcomes_are_unchanged() -> None:
    assert _evaluate(RuleBased(name="r", regex=(r"^hello",)), "hello world").status is Status.PASS
    failed = _evaluate(RuleBased(name="r", regex=(r"^hello",)), "bye")
    assert failed.status is Status.FAIL
    assert failed.reason_code == "RULE_REGEX_NO_MATCH"


def test_rule_based_worker_failure_is_an_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _use_fake_worker(monkeypatch, tmp_path, "crash_worker2", "raise SystemExit(3)\n")
    result = _evaluate(RuleBased(name="r", regex=(r"^hello$",)), "hello")
    assert result.status is Status.ERROR
    assert result.details == {"regex_worker_failed": True}
