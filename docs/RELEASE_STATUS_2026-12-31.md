# Release status (2026-12-31, final M16 corrective pass)

Status: **Local only.** Nothing here is committed, pushed, tagged, merged or published. Historical records are not
rewritten; this document supersedes stale statements by dated evidence. Earlier records (`RELEASE_EVIDENCE.md`,
`MILESTONE_16_RECORD.md`, `RESIDUAL_RISK_ACCEPTANCE.md` RR-08) carry a dated addendum pointing here.

## 1. Release blocker matrix

| # | Blocker | State | Evidence |
|---|---|---|---|
| 1 | Test suite | **Pass** | 649 passed (source tree, Python 3.13); 649 passed from the extracted sdist against the installed package (3.11 and 3.13). Updated 2026-12-31, section 15 |
| 2 | Lint, format, types | **Pass** | ruff check and format clean; mypy --strict clean on 75 files |
| 3 | Dependency audit (pip-audit) | **Pass after fix** | Was exit 1: 30 advisories for filelock 4.2.4 (dev-only). filelock 4.6.1; exit 0 |
| 4 | Secret scan, full history | **Pass** | gitleaks 8.30.1, 18 commits (all refs, merges included); no leaks. Positive control detected (exit 1) |
| 5 | Packaging: local-only files excluded | **Pass** | Artifact test (6 tests) with 15 planted files; sdist allowlist |
| 6 | Clean artifacts: quickstart and regression pair | **Pass** | Installed wheel; 5 PASS; compare exit 1; findings exactly as expected |
| 7 | TRD-223 benchmark target (512 MiB peak RSS) | **Pass at the 1.5M-node cap, conditional** | Highest accepted shape peaks at 424.2 MiB (depth-64 JSON at the cap). Frozen shapes A and E are rejected by the cap. Section 15 (supersedes the 2026-12-31 entry in section 4) |
| 8 | RR-03 regex execution | **Implemented; founder to accept or reject** | Child-process guard; 44 tests (3 runs). Waits and exits in section 15 and `REGEX_REVIEW.md` §6.1. Not verified on Linux or Windows |
| 9 | Name (G-2) | **Blocked** | Brindlex provisional; checklist in `NAME_CLEARANCE_CHECKLIST.md`; decision record blank |
| 10 | Risk acceptance RR-01 to RR-08 | **Open (blank fields)** | Founder decision |
| 11 | Private vulnerability reporting | **Not configured** | Instructions in `SECURITY_REPORTING_SETUP.md` |
| 12 | CI action pins | **Adopted in the CI commit (not pushed)** | Verified SHAs for checkout v7.0.1, upload v7.0.2, download v8.0.2, setup-uv v10.4.2 (all node24). See section 15 |
| 13 | macOS CI rerun (PR #2) | **Passed on rerun** | Earlier record; cancellation did not recur |

## 2. Verified test and check results (2026-12-31, after all changes)

| Command | Result |
|---|---|
| `uv run pytest -q` (working copy, Python 3.12.13, macOS 27.4) | 615 passed in 5.59–5.77 s |
| Same suite from the extracted sdist (`tar -xzf`, run in the extracted directory) | 615 passed in 5.78 s |
| `uv run ruff check .` | All checks passed! |
| `uv run ruff format --check .` | 80 files already formatted |
| `uv run mypy --strict src tests --exclude ' [0-9]+\.py$'` | Success: no issues found in 75 source files |
| `uv lock --check` | Resolved 41 packages (lock current) |
| `uv run --locked pip-audit` | No known vulnerabilities found; exit 0. The project itself is skipped (not on PyPI), as in CI |
| `uv build` | Built wheel and sdist (checksums below) |
| Clean venv from wheel: `evalforge --version` | `evalforge 0.0.0.dev0`; only `regressionforge 0.0.0.dev0` installed (no runtime dependencies) |

Environment: macOS 27.4 (arm64, Apple M4, 10 CPU, 16 GiB). Python 3.12.13 for the venv and tests. The project supports
3.11 to 3.13; this pass ran only 3.12. uv used locally: **0.11.10**. The project records **0.13.6** (CI pin, see
`TOOLING_VERIFICATION.md`); the lock was produced by 0.11.10, which is recorded as a mismatch.

Artifact checksums are recorded in `~/code/evalforge-audit/checksums_2026-12-31.txt`, not here: the sdist contains
`docs/`, so any later documentation edit changes its checksum. They are for a local build of uncommitted changes and
are not release artifacts.

## 3. Coverage (G-1; dev-only `coverage==7.18.0`)

Measured with `coverage run --branch --source=src/evalforge -m pytest` on the current code (615 tests):

| Measure | Covered / total | Percent |
|---|---|---|
| Lines | 3,115 / 3,337 | 93.35% |
| Branches | 882 / 1,016 | 86.81% |

No threshold is set. `_regex_worker.py` reports 0% because it runs in a child process that coverage does not trace;
the child is exercised through the guard tests. `regex_guard.py` reports 94%.

## 4. TRD-223: dataset limits and memory

Limits adopted: `MAX_DATASET_BYTES` 50 MiB (52,428,800), `MAX_CASES` 100,000. Streaming: **deferred, but the target
failed, so it is now a decision** (see below). The 512 MiB figure is a benchmark target, **not a hard runtime cap**.

Method: `load_dataset` in a fresh venv Python process, `/usr/bin/time -l` (maximum resident set size), three runs per
shape, synthetic data in the scratchpad (not in the repository). Shapes: many small values (A), nested objects at
depth 58 (B), long ASCII strings (C), Unicode (D: 3-byte CJK and 4-byte emoji, each string under the 1 MiB string
limit), and one `.json` single-document file (E).

| Shape | Format | File | Cases | Wall time | Max RSS | Target (512 MiB) |
|---|---|---|---|---|---|---|
| A many small values | JSONL | 26.80 MiB | 100,000 | 5.2 s | 364 MiB | pass |
| **B nested objects (depth 58)** | JSONL | 48.45 MiB | 100,000 | 13.1–13.5 s | **2,168–2,342 MiB (2.27–2.46 GB)** | **FAIL (4.2–4.6×)** |
| C long strings | JSONL | 47.64 MiB | 50 | 1.0 s | 264 MiB | pass |
| D Unicode | JSONL | 46.49 MiB | 50 | 0.5 s | 266 MiB | pass |
| E many small values | JSON | 26.89 MiB | 100,000 | 5.1 s | 386 MiB | pass |

Earlier, separately: 100,000 cases filling 50 MiB (one case per ~524 bytes) peaked at 387 MiB (2.01 s). The earlier
49.99 MB file (60,248 cases) peaked at 331 MiB.

Reading: peak memory tracks the number of Python objects (nested dict nodes), not the file size. Shape B has about
5.8 million dict nodes and roughly 400 bytes each in memory.

Boundary behaviour (verified earlier, unchanged): exactly at the byte limit is accepted; one byte over is rejected by
`stat` before reading. Exactly 100,000 cases is accepted; 100,001 is rejected with top-level `DATASET_INVALID` and
nested `DATASET_LIMIT_EXCEEDED` (line 100,001). Tests added this pass check the nested detail for the case limit and
for the depth limit (JSON), so the error semantics are pinned.

**Decision needed (target failed).** Options, none implemented:
1. Add a total-node cap during parsing (new limit; impact on accepted data; must be measured).
2. Streaming parser for JSONL (larger change; the deferred item).
3. Lower depth or case limits (changes accepted datasets).
4. Keep the target as a documented failure for nested-heavy datasets, with a user warning.

Recommendation: option 1 with a measured cap, because it is the smallest change that bounds the failing shape. It needs
your approval, and it expands scope under CLAUDE.md, so it is not done in this pass.

## 5. Packaging and artifact tests

- `tests/test_artifacts.py` (6 tests): builds from a copy of the repository with 15 synthetic planted local-only files
  (`product-ide.json`, `sources.json`, `.product-ide/index.sqlite`, `.env` at the root and in the package,
  `.evalforge/` run data, `.pytest_cache`, `.ruff_cache`, `.mypy_cache`, `.coverage`, `dist/`, `build/`,
  `__pycache__` in package and tests, `.venv/`). Asserts none appear in the wheel or the sdist; the wheel holds only
  `evalforge/` and dist-info; no `Requires-Dist`; LICENSE in both; tests and examples in sdist only.
- Sdist allowlist (`[tool.hatch.build.targets.sdist] only-include`): tracked project content only. The planning files
  stay included because committed documents link to them (TST-DOC-005 fails without them).
- Exclusion of `.product-ide/`, `product-ide.json` and `sources.json` from the sdist is explicit as well.
- NOTICE still contains `YEAR_OF_INITIAL_PUBLICATION` (OD-01). Not changed.

Gap: the planted `.env` file is excluded by `.gitignore`, which hatch honours. If `.gitignore` changes, the test
catches it.

## 6. Secret scanning and history

- Full history with merge diffs: `gitleaks git --log-opts="--all --full-history -m"` (gitleaks 8.30.1, the CI pin),
  redacted. Result: 18 commits scanned, no leaks.
- Positive control in a scratch repository (a non-example synthetic AWS-style key): detected (`generic-api-key`,
  exit 1). The raw key is absent from the redacted report. The control key is not in this repository.
- Limit: gitleaks scans text patches. Binary blobs in history are not scanned as text.
- Commit signing status (DCO, unchanged history): 14 non-merge commits; 13 have no sign-off; `bc47f67` is signed.
  History is not rewritten.

## 7. DCO and CI

- **Prospective DCO** (the `dco` job runs on pull requests only). Test on synthetic repository: unsigned commit in range
  exits 1; all signed exits 0; wrong arguments exit 2. `tests/test_scripts.py` covers the script.
- **Push events do not run the DCO job.** Pull requests do, against their base range.
- **CI action pins** (`.github/workflows/ci.yml`): `actions/checkout@v4`, `actions/upload-artifact@v4`,
  `actions/download-artifact@v4`, `astral-sh/setup-uv@v6`. Latest releases seen via GitHub API: checkout v7.0.1,
  upload-artifact v7.0.2, download-artifact v8.0.2, setup-uv v10.4.2.
- **Official notice (2026-09-23)**: Node 20 is no longer available on GitHub Actions runners; JavaScript actions run on
  Node 24. The v4 action pins therefore run on a runtime GitHub no longer provides. This is a justified upgrade to
  Node 24 builds. Changes are not made in this pass because CI behaviour cannot be verified here: test the bump on an
  isolated branch first, and read each new major's release notes. Upgrade choice is for the owner.

## 8. Regex (RR-03)

Implemented option 2 (see `REGEX_REVIEW.md` §6): a child Python process per regex match, deadline 1.0 s (proposed),
killed on timeout or failure, fail-safe `ERROR`. Standard library only. Tests: 23 in `tests/test_regex_guard.py`, passing
five consecutive runs. Measured: timed-out call returns in 1.008 s; per-call overhead about 19 µs; cold start about 40 ms.

One invariant changed, on purpose: the static test that forbade `subprocess` in `src/` now allows it in
`regex_guard.py` only, and forbids `shell=True` everywhere (`TST-SEC-003b`). This needs your confirmation.

Not proven: Windows and macOS CI runs of the guard tests (not yet executed); resource limits of the child (none
applied); behaviour under very heavy concurrent load (one child, serialised).

## 9. Residual risks RR-01 to RR-08 (individual review; acceptance fields blank)

Acceptance fields in `RESIDUAL_RISK_ACCEPTANCE.md` are **left blank for founder review**. Review of evidence:

| ID | Evidence confirmed in this pass | Recommendation to the founder (not an acceptance) |
|---|---|---|
| RR-01 | Trusted-code design documented; config validation does not import the target (test present) | Accept as documented MVP limitation, with the trusted-code warning in user docs. Severity High; the owner must decide explicitly. |
| RR-02 | Timed-out thread counted as possibly running (test present); isolation not in MVP | Same as RR-01: an explicit decision required (OD-06). Not mitigated in this pass. |
| RR-03 | Now a bounded child process (section 8); the nested-repeat guard remains a first filter | Accept with the documented limits, or reject until the owner has reviewed the design. Do not describe it as a sandbox. |
| RR-04 | Hash-change detection test; rewrite-with-recomputed-hash is a documented miss | Accept as documented; signing is deferred (OD-29). |
| RR-05 | Redaction tests, including documented misses | Accept as documented; the unlisted-format gap remains. |
| RR-06 | `io_mode` choices; default export excludes I/O (test present) | Accept as a user-choice risk, with DATA_HANDLING guidance. |
| RR-07 | Banned-claims scan and report footer tests | Accept; the scan covers listed phrases only. |
| RR-08 | Runtime dependencies empty (test); pip-audit now in CI and passing after the filelock upgrade. The register text "not yet in CI" is stale. | Accept, with the register text corrected by the owner. |

No risk was reclassified by this pass. Severity values are those in the threat model.

## 10. Stale records: reconciled by addendum (originals preserved)

- `RELEASE_EVIDENCE.md`: "546 passed" was true then; the current count is 615 (this document, section 2).
- `MILESTONE_16_RECORD.md`: blockers 4 and 5 are resolved (remote exists; secret scan ran in CI and locally). The
  "58 changed files; nothing committed" line is historical.
- `RESIDUAL_RISK_ACCEPTANCE.md` RR-08: "Audit not yet in CI (M15)" is stale; pip-audit runs in CI.
- `PERFORMANCE_MEASUREMENT.md`: TRD-223 stays Open; this document has the current measurements.
- `TRACEABILITY.md`: no status changed in this pass (TRD-223 Open; RR-03 is a founder decision).

## 11. Owner actions and decisions (not done by this pass)

1. TRD-223: choose among the four options in section 4.
2. RR-01 to RR-08 acceptance (blank).
3. Confirm D-7 as recorded (section 12).
4. Enable GitHub private vulnerability reporting (`SECURITY_REPORTING_SETUP.md`); decide the maintainer contact (OD-17).
5. Name: complete `NAME_CLEARANCE_CHECKLIST.md`; G-2 remains blocked until then.
6. CI action upgrade to Node 24 builds: test on an isolated branch first.
7. Confirm the regex subprocess invariant change (section 8).
8. Confirm the sdist allowlist and coverage pin.
9. uv version: align local uv with the project's 0.13.6 before the next lock change.

## 12. D-7 (approved 2026-12-31 as written; recorded in `API_REFERENCE.md`)

Evaluator classes are instantiated once with no arguments; target classes are refused; functions and instances are
permitted. No behaviour change. Recorded in `API_REFERENCE.md` under "Class rules (D-7, approved 2026-12-31)".

## 13. Approved by the owner (pasted decisions, 2026-12-31)

- Coverage dev pin `coverage==7.18.0`; `.coverage` ignored by git.
- Packaging exclusion and sdist allowlist (section 5).
- Prospective DCO policy; unsigned history kept unchanged.

Not in the pasted decisions, made in this pass to clear a security finding, **needs owner confirmation**:
- filelock 4.2.4 -> 4.6.1 (transitive, dev only), resolving 30 pip-audit advisories.

## 14. Local diff

The diff for review is in `~/code/evalforge-audit/m16_corrective_pass_2026-12-31.diff`. It is not committed.

## 15. Final M16 release-candidate preparation (2026-12-31, second remediation pass)

Scope: local only. No commit, push, merge, tag or publication. Checksums of this candidate are in
`~/code/evalforge-audit/checksums_rc_2026-12-31.txt`; the build output is in the scratch folder listed in §15.7.

### 15.1 TRD-223: 1.5M total-node cap (retained for v0.1 alpha; conditional)

The cap is `limits.MAX_JSON_NODES = 1_500_000` (containers, keys, strings and bare literals; structural
punctuation is not counted). No weighted complexity model is introduced. The cap is a **complexity limit**, not a
memory cap, and the memory numbers below are measured, not guaranteed.

Measured on macOS 27.4, arm64, venv Python 3.13, default limits, `ru_maxrss` from `/usr/bin/time -l`, three runs
per shape (the table shows the worst of each set; the three runs of each shape agreed to within 1.3 MiB):

| Shape (file generated this pass) | Format | Cases | Counted nodes | Outcome | Peak RSS | Share of 512 MiB |
|---|---|---|---|---|---|---|
| U: 100,000 cases x 15 nodes, unique keys | JSONL | 100,000 | 1,500,000 | Accepted | 200.5 MiB | 39% |
| U: 99,999 x 15 + 1 x 16 | JSONL | 100,000 | 1,500,001 | **Rejected** (DATASET_LIMIT_EXCEEDED) | 132.6 MiB | — |
| U: 100,000 cases x 15 nodes | JSON | 100,000 | 1,500,000 | Accepted | 229.1 MiB | 45% |
| U: 99,999 x 15 + 1 x 15, in an array | JSON | 100,000 | 1,500,001 | **Rejected** | 43.3 MiB | — |
| Chain: prefix of unique-key deep chain (depth 21) padded to cap | JSONL | 33,334 | 1,500,000 | Accepted | 361.7 MiB | 71% |
| Chain: same records in an array | JSON | 33,334 | 1,500,000 | Accepted | 392.3 MiB | 77% |
| Deep 60: 12,397 records of depth 60, padded | JSON | 12,397 | 1,500,000 | Accepted | 422.8 MiB | 83% |
| **Deep 64: 11,628 records of depth 64 (maximum depth), padded** | JSON | 11,628 | 1,500,000 | **Accepted (highest measured)** | 424.2 MiB | **83%** |
| Deep 60, one node over | JSON | 12,397 | 1,500,001 | **Rejected** | 43.5 MiB | — |
| Frozen A_small_values (JSONL, 100k cases) | JSONL | 100,000 | 8,700,000 | **Rejected** (frozen rejection, kept) | 105.4 MiB | — |
| Frozen E_small_values (JSON, 100k cases) | JSON | 100,000 | 8,700,001 | **Rejected** (frozen rejection, kept) | 77.2 MiB | — |

Accepted shapes all stay below the 512 MiB benchmark target. The highest accepted shape is depth 64 in JSON at the
cap, at 424.2 MiB (83% of 512 MiB). **The target passes; no stop condition is triggered.** The earlier 1.5M-cap
evidence (unique-key worst case, 369 MiB) is consistent with these figures.

**Effective case capacity.** The 100,000-case limit is reachable only when the average case has at most 15 counted
nodes. A typical dataset of cases with larger inputs (for example the frozen shapes A and E, about 87 nodes per case)
is rejected at about 17,000 cases. Deeper or wider cases reduce capacity further (about 11,600 deep cases). The
owner should document this as a v0.1 alpha constraint; it is not a claim that every 100,000-case dataset is
supported.

**Deterministic rejection.** Each over-cap file is rejected at exactly the first node over the cap (the error reports
"more than 1500000 JSON nodes"). The check runs after the depth prescan and before `json.loads`, so the same input is
rejected at the same point in JSON and JSONL.

Frozen shapes A and E remain rejected under this cap; this is reported, not changed. Owner options, not chosen on
the owner's behalf: keep the cap and document the capacity (current), a weighted model (not in scope), or raise the
cap with new measurements.

### 15.2 Regex deadline: confirmation against the earlier findings

See `docs/REGEX_REVIEW.md` §6.1 for the wait table. Summary:

- Bounded by the deadline: lock wait, request write, answer read, answer length (4096 characters).
- Not deadline-bounded: child start (`Popen` returns after exec; cold start with spawn measured at 42 ms); teardown
  (three waits of 2.0 s each, worst case about 6 s after the deadline).
- Lingering children: a new test asserts that every child created in a failing call has exited, for five failure
  scenarios. Parent exit (normal, `os._exit`, SIGKILL) leaves no child, checked with `kill -0`.
- A docstring error (teardown described as two waits) was corrected to three.
- The test that was named "start-up time is inside the deadline" measured the child's sleep, not start-up. It is
  renamed. Start-up is not claimed to be covered.
- Not claimed: cross-platform verification. Linux and Windows have not run the guard.

### 15.3 Node 24 CI pins and the candidate matrix

- Pins (verified): checkout v7.0.1 `3d3c42e5…`, upload-artifact v7.0.2 `cf430e03…`, download-artifact v8.0.2
  `9000827c…`, setup-uv v10.4.2 `36300bab…`. All four use `node24`. SHAs were re-verified against the repositories'
  tag lists. Compatibility notes: `CI node24 candidate matrix` document in the audit folder.
- New job `package-matrix` (in `.github/workflows/ci.yml`): for Linux, macOS and Windows × Python 3.11 and 3.13 ×
  wheel and sdist. Each leg installs the artifact into a new venv outside the checkout, asserts the import location
  (site-packages, not the checkout), runs the quickstart (config validate, dataset validate, run) and the regression pair
  (baseline, candidate, compare, and the findings are compared with `expected_findings.json`), with proxies pointed at
  an unreachable port. The sdist leg also runs the full test suite against the installed package
  (`pytest -o pythonpath=` from the extracted sdist).
- Local results (macOS only): all four combinations pass (3.11 and 3.13, wheel and sdist). The sdist suite passes
  649 tests on each of 3.11 and 3.13 against the installed package.
- Not run: Linux, Windows, and any GitHub Actions run. The `bash` script path has not been exercised on Windows.
- The proxy block shows that the demos do not need the network when proxies are unreachable. It is not an
  operating-system network sandbox.

### 15.4 uv mismatch (local 0.11.10, CI 0.13.6)

The lock was checked under the CI version without changing the pin:

- `uvx --from uv==0.13.6 uv lock --check`: passes (lock unchanged).
- `UV_PROJECT_ENVIRONMENT=<scratch> uvx --from uv==0.13.6 uv sync --locked`, then `uv run --locked pytest`: 649 passed.
- uv 0.13.6 wheel (macOS arm64) on PyPI: not yanked; sha256 `51361029b7cf91185d0092c4b356d110b4ad629e9cb11593f1e006ac72a72ca9`.

The pin stays at 0.13.6 in CI. Local 0.11.10 remains recorded in `TOOLING_VERIFICATION.md`; the lock is reproducible
under both.

### 15.5 Local gates on the final tree

| Gate | Result |
|---|---|
| ruff check | All checks passed |
| ruff format --check | 80 files already formatted |
| mypy --strict | Success, no issues in 75 source files |
| uv lock --check (uv 0.11.10 and 0.13.6) | Passes |
| pytest (source tree, Python 3.13) | 649 passed |
| Source coverage (branch) | Lines 3,212 / 3,407 = **94.28%**; branches 914 / 1,044 = **87.55%** (earlier: 93.35% and 86.81% on a smaller tree) |
| pip-audit (locked env) | No known vulnerabilities found. `regressionforge` is skipped (not on PyPI), as in CI |
| Build | `regressionforge-0.0.0.dev0-py3-none-any.whl` and `.tar.gz` built on the final tree |
| `scripts/check_artifacts.py` | Passed for both artifacts |
| Clean install, Python 3.11 and 3.13, wheel and sdist (macOS) | 4 of 4 passed |
| Extracted-sdist suite, installed package (3.11 and 3.13) | 649 passed each |
| Stray regex workers after runs | None |

Checksums (sha256) of the final build are recorded outside the repository, in `~/code/evalforge-audit/checksums_rc_2026-12-31.txt`, because writing them here would change the sdist that they describe.

### 15.6 Remaining gates (not closed by this pass)

1. Owner decision on the TRD-223 capacity constraint (section 15.1).
2. Linux and Windows results for the regex guard and the package matrix (CI only).
3. RR-01 to RR-08 acceptance (blank; founder decision).
4. Name: G-2 clearance blocked; Brindlex provisional (no rename, no registration, no clearance service).
5. Private vulnerability reporting and maintainer contacts: not configured.
6. Commit plans (section 15.8) need explicit approval before any commit; nothing has been committed, pushed, merged, tagged or published.

### 15.7 Scratch inventory (nothing deleted)

Scratch folder: the session scratch area, outside the repository (its location is recorded in the local audit folder, not here). This pass added `cap_boundary/` (boundary and
shape files, about 90 MB), `pkgcheck/` (build outputs and install venvs, about 113 MB), and `uv013-env/` (about 121 MB,
the uv 0.13.6 environment). The full inventory with sizes, ownership and retention recommendations is in
`~/code/evalforge-audit/scratch_cleanup_inventory_2026-12-31.md`. No file has been deleted.

### 15.8 Commit plans

Plans are in `~/code/evalforge-audit/commit_plans_2026-12-31.md` (code and docs plan; CI plan), each with the exact
changed files and a DCO sign-off line for approval. Not committed.
