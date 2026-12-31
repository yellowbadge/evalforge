# Regex Review (SECURITY §7; THR-003; RR-03)

Status: **Milestone 13 review. Findings and measurements recorded; one partial mitigation added.**

## 1. Scope

Every regular expression in `src/evalforge`, found by a search of `re.` calls:

| Location | Pattern source | Risk |
|---|---|---|
| `evaluators/builtin.py` (`RuleBased`, `regex` rule) | **User configuration** | Can be slow (Python `re` has no timeout) |
| `config.py` (`CALLABLE_RE`, `DOTTED_PATH_RE`, `EVALUATOR_NAME_RE`) | Fixed; applied to configuration strings | Checked below |
| `models.py` (`CASE_ID_RE`, `EVALUATOR_NAME_RE`, `HASH_RE`, `SCHEMA_RE`) | Fixed; applied to stored or input text | Anchored, bounded classes |
| `redaction.py` (credential patterns) | Fixed; applied to stored text | Bounded classes; applied after the text length is already capped |
| `reporting/sanitize.py` | Fixed character class | Single class, no repetition |

## 2. Findings

### 2.1 The user-supplied rule pattern is the risk

A nested repeat such as `(a+)+$` takes exponential time in Python's backtracking engine. The measurement below uses
the threat-model example, a pattern run against `a`×n followed by `b`, on one run per size (Python 3.13.5, macOS arm64):

| n (a's) | Time to return a result |
|---|---|
| 14 | 2.4 ms |
| 16 | 8.5 ms |
| 18 | 27.7 ms |
| 20 | 110.8 ms |
| 22 | 380.9 ms |

Each step of two characters multiplies the time by about 3.5 to 4. At 30 characters the time is in the order of minutes.
A single run did not finish for a 10,000-character input, so no measurement was taken for that size.

**The existing output cap does not prevent this.** The rule evaluator refuses outputs over 1 MiB (decision D-5, an
ERROR, never a quality FAIL). A 30-character input is far below that limit, so the cap does not apply.

### 2.2 Mitigation added in Milestone 13 (partial)

`config._regex_problem` now refuses a pattern in which a repeated group contains a repeat, such as `(a+)+`, `(\w*)*`,
or `(ab+)*`. The check is a single regular expression over the pattern text. Tests:
`test_nested_repeat_patterns_are_refused_at_configuration` (refused) and `test_ordinary_patterns_are_accepted`
(`\d+`, `(ab)+`, `(a|b)+`, `[a-z]+@[a-z]+` accepted).

What the guard does **not** catch:

- overlapping alternations inside a repeat, such as `(a|aa)+`, `(a|a?)+`;
- patterns where the exponential behaviour comes from a backreference or from lookaround;
- nested repeats written with the `{m,n}` quantifier forms only partly covered (`(a+){2,}` is covered; `(?:a|a)+` is not);
- patterns that are slow for reasons other than nesting.

Because it is a heuristic, the guard is a partial mitigation. RR-03 remains open until the owner accepts it or a
complete control is chosen (see §4).

### 2.3 Fixed patterns are linear

Measured on 200,000-character inputs (Python 3.13.5):

| Pattern | Input | Result | Time |
|---|---|---|---|
| `CALLABLE_RE` | `a.` repeated, then `!` | no match | 3.5 ms |
| `CALLABLE_RE` | `a` × 200,000, then `:` | no match | 3.2 ms |
| `DOTTED_PATH_RE` | `a.` repeated, then `!` | no match | 4.1 ms |

Their repeated groups begin with a literal `.`, so each repetition is unambiguous and matching does not backtrack
exponentially.

### 2.4 Inputs to the redaction patterns

The credential patterns are applied to text that has already been capped by the output limits, and each is a
bounded character class with a fixed prefix. They contain no nested repeats.

## 3. Limits that apply

- Pattern length: at most 512 characters (TRD-091; `limits.MAX_REGEX_CHARS`).
- Output length for the regex rule: at most 1 MiB; over that is an ERROR with `input_too_long` (D-5).
- Compilation errors are reported as configuration errors, not run errors.
- Regex matching is not interrupted by a timeout. Python's `re` cannot be stopped from another thread.

## 4. Options for the owner (RR-03)

1. **Accept RR-03** with the partial guard, the documented limits, and this review. Users with untrusted patterns
   must not use `RuleBased` on large outputs.
2. **Run regex matching in a separate process with a deadline.** Complete for the timeout, but adds a process per
   check and is the same design question as OD-06. Deferred to the isolation reassessment.
3. **Replace `re` with a linear-time engine** (a third-party dependency). Conflicts with the zero-runtime-dependency
   rule (OD-15).

Recommendation: option 1 for the MVP, with the warning in the user documentation, and option 2 considered together with
process isolation after the MVP (PROCESS_ISOLATION_REASSESSMENT).

## 5. Tests

- `tests/test_security.py::test_regex_pattern_length_is_limited`
- `tests/test_security.py::test_nested_repeat_patterns_are_refused_at_configuration`
- `tests/test_security.py::test_ordinary_patterns_are_accepted`
- `tests/test_security.py::test_rule_based_input_is_capped_before_matching`

## 6. Implemented: bounded execution (option 2; recorded 2026-12-31)

Decision: option 2 is implemented, using the standard library only (no runtime dependency).

- **Design.** `src/evalforge/regex_guard.py` runs each match in a child interpreter
  (`python -P -m evalforge._regex_worker`, `PYTHONPATH` set to the package root). The request is one JSON line; the
  answer is one JSON line. The parent waits up to `limits.REGEX_TIMEOUT_SECONDS` (1.0 s, proposed). On timeout or any
  protocol or worker failure the child is killed and its outcome is `TIMEOUT` or `FAILED`. Neither is a match.
- **Result mapping.** `RuleBased` returns `ERROR` (`EVALUATOR_EXCEPTION`, detail `regex_timeout: true` or
  `regex_worker_failed: true`). A `FAILED` outcome never yields `PASS` or `FAIL`.
- **Cross-platform.** `subprocess`, threads and `Popen.kill` only. Not tested on Windows in this environment; the CI test
  matrix (Ubuntu, macOS, Windows) is expected to run `tests/test_regex_guard.py` on all three; that run has not yet happened.
- **Security invariant change.** The static test `test_no_unsafe_deserialisation_or_process_modules_in_source` forbade
  `subprocess` in all of `src/`. It now allows `subprocess` only in `regex_guard.py`
  (`test_subprocess_is_confined_to_the_regex_guard_and_never_uses_a_shell`), and forbids `shell=True` everywhere.
- **Limits (not claimed as a sandbox).** The child is not restricted in memory, file system or network. A match in
  progress consumes memory until it is killed. The deadline bounds the caller's wait and the child's life; it does
  not bound what the child can read. Startup costs about 40 ms (measured, cold start). Per-call overhead is about 19 µs
  for a short string (measured; in-process `re.search` is about 0.3 µs). One child serves one request at a time; calls
  are serialised by a lock.

### Evidence (2026-12-31, macOS 27.4, arm64, Python 3.12.13)

- `tests/test_regex_guard.py`: 23 tests, passing on five consecutive runs.
- Timeout: `(a|aa)+$` on 40 `a` characters followed by `!` returns `TIMEOUT` in 1.008 s with a 1.0 s deadline. The
  child is killed (`worker.exited()`), and the next call starts a new child and returns the correct result.
- Repeated requests: 300 calls reuse one child, with correct results.
- Malformed requests (non-JSON, wrong types, invalid regex sent directly to the child) return `FAILED`; the child
  survives and answers the next good request.
- Child killed mid-session, worker module missing, interpreter missing: all return `FAILED`; the parent never reports
  a match.
- `RuleBased` integration: timeout is an `ERROR` with the marker; normal PASS and FAIL outcomes are unchanged.

### Limitations that remain

- RR-03 is closed as a mitigation for the regex rule's wait and runaway time. It is not a full target sandbox (out of
  scope), and the nested-repeat guard in `config.py` remains as a first filter.
- Acceptance of residual risk remains a founder decision. The acceptance fields in `RESIDUAL_RISK_ACCEPTANCE.md` stay
  blank.

### 6.1 Addendum 2026-12-31 (second pass; current status, earlier text kept above)

The earlier §6 text is historical. Its test count (23), timing (1.008 s) and Python version (3.12) are superseded
by the figures below. The 2026-12-31 audit found these gaps in the first implementation; each is now addressed:
blocking stdin write without a deadline; lock wait without a deadline; start-up outside the deadline; unbounded
answer line; teardown of up to 10 s; `atexit` close waiting without a bound.

**Which waits are bounded (current `regex_guard.search`, timeout measured from entry)**

| Wait | Bound | Behaviour on expiry |
|---|---|---|
| Shared lock (`_lock.acquire`) | remaining time to the deadline | `TIMEOUT` "another regular-expression check is running" |
| Child start (`subprocess.Popen`) | **not** deadline-bounded; returns once the OS has executed the child (cold start with spawn measured at 42 ms) | start failure is `FAILED` "could not start the worker" |
| Request write (writer thread) | remaining time to the deadline | `TIMEOUT` "the request could not be sent in time" |
| Answer (reader thread and queue) | remaining time to the deadline | `TIMEOUT` "the regular expression did not finish" |
| Answer line length | capped at 4096 characters (`readline` limit) | `FAILED` "the worker's answer was too long" |
| Malformed or missing answer | immediate | `FAILED` |
| Kill and reap (`kill`) | three waits, each `_TEARDOWN_SECONDS` = 2.0 s: child reap, writer join, reader join | not part of the deadline |
| `close()` at exit (`atexit`) | lock wait 2.0 s; if the lock is held, the child is left to exit on EOF | no kill |

Worst-case return after a deadline is therefore about 6 s of teardown, not 2 s; the earlier docstring under-stated it
and has been corrected. The deadline itself covers the four rows above; it does not cover start-up or teardown.

**Evidence (2026-12-31, macOS 27.4, arm64, Python 3.13 venv; Linux and Windows not run)**

- `tests/test_regex_guard.py`: 44 tests, passing on three consecutive runs (about 5 s each), with no worker process
  left afterwards.
- New in this pass: `test_every_child_created_in_a_failing_call_is_reaped` (5 scenarios: catastrophic pattern,
  child that never reads a 1.1 MB request, crash at start-up, garbage answer, oversized answer). It records each child
  created and asserts that every one has exited and that `_current` is `None`.
- Blocked write: a child that never reads a 1.1 MB request returns `TIMEOUT` within the deadline plus slack.
- Catastrophic pattern: `(a|aa)+$` on 40 `a` characters then `!`, deadline 1.0 s: returns in 1.006 s (earlier run,
  5 runs, 1.006 to 1.007 s).
- Timing of a normal call (500 calls): median 39 µs, cold start with spawn 42 ms.
- Parent exit with a live child (checked in three modes, child PID then `kill -0`): normal return, `os._exit` and
  SIGKILL all leave the child gone within 1.5 s. The child exits on EOF of its stdin when the parent dies.
- Lock contention: a second caller waiting for a held child returns `TIMEOUT` at its own deadline.

**Limits that remain (precise, not a sandbox)**

- Not measured on Linux or Windows in this environment. CI runs `tests/test_regex_guard.py` on Ubuntu, macOS and
  Windows (test matrix) and the clean install matrix; those runs have not happened.
- The child is not restricted in memory, file system or network. A deadline limits how long the caller waits and how
  long the child lives; it does not limit what the child reads or allocates.
- Start-up is outside the deadline (see the table). A child that is slow to start is bounded only by the OS.
- Teardown can add up to about 6 s after the deadline in the worst case (three 2.0 s waits); typical teardown is
  milliseconds.
- Acceptance of residual risk remains a founder decision. `RESIDUAL_RISK_ACCEPTANCE.md` acceptance fields stay blank.
