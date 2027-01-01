# Changelog

All notable changes are recorded here. Version 0.1.0a1 is a release candidate. It has not been published, and its
distribution name is not cleared (gate G-2).
Version numbers follow the policy in TRD-240 once a release is approved.

## 0.1.0a1 (release candidate, not published)

### Added

- Dataset loading and validation for JSON and JSONL, with limits and structured errors (Milestones 3, 5).
- Target interface, timeouts, and the evaluation runner, with the built-in evaluators (Milestones 4 to 6).
- Run storage with integrity hashes, a lock file, and a reader (Milestone 7).
- Text and JSON reports, with a fixed footer on every summary (Milestone 8).
- Run comparison with refusals and explicit overrides (Milestone 9).
- Regression findings with the `[regression]` thresholds (Milestone 10).
- The `evalforge` command line and the Python API (Milestone 11), including progress lines, comparison
  text export, per-target timeouts, and the object-level API (`Suite`, `Run`, `Dataset.from_cases`).
- Security verification: static checks, a network-disabled run, a seeded malformed-input corpus, and a
  verification matrix (Milestone 13). Regex guard for nested repeats.
- End-to-end tests, a seeded regression pair with an expected findings manifest, a requirements
  traceability register, and documentation checks (Milestone 14).
- Packaging checks, a CI workflow with audit, build, DCO, and secret-scan jobs, and synthetic examples
  (Milestone 15).

### Added (logging)

- Logging under the `evalforge` logger (TRD-190 to TRD-194). The command line adds `-v`, `-vv`, `-q` and `--no-color` to every command.

### Fixed

- The `evalforge` command now finds a target or custom evaluator in the configuration's directory. Before, the console script could not import it.
- A case the run stopped before reaching is recorded as `NOT_EXECUTED` (TRD-103). Before, it was not recorded.

### Changed

- `run_cases` takes an optional progress callback and honours a per-target timeout.
- `resolve_run` accepts run IDs as plain names only. A reference that reaches outside the run root is
  refused (found during Milestone 13).
- The comparison exit status is `pass`, `regression`, or `refused`.
- Datasets are capped at 1,500,000 total JSON nodes (values, keys and containers). The owner accepted this cap for the
  alpha on 2027-01-01 (TRD-223). It is a complexity limit, not a runtime memory guarantee. See
  `docs/PERFORMANCE_MEASUREMENT.md`.
- Rule-based regex checks run in a child process with a 1-second deadline (RR-03).
- Source headers and `NOTICE` carry the copyright year 2026 (first commit 2026-10-27; OD-01).
- CI actions are pinned to Node 24 releases by commit SHA. The clean install check runs the wheel and the sdist on
  Ubuntu, macOS and Windows with Python 3.11 and 3.13.
- Version set to 0.1.0a1.

### Security

- Run references containing path separators or `..` are refused (threat THR-007).
- Nested repeated groups in rule-based regex patterns are refused at configuration time (threat THR-003;
  partial mitigation, see docs/REGEX_REVIEW.md).

### Known limitations

- Targets and custom evaluators are trusted code and are not sandboxed (RR-01).
- Timeouts are best-effort; a timed-out target is not stopped, and process isolation is not in this release (RR-02, OD-06).
- Regular expressions run in a child process with a 1-second deadline. The child is not a sandbox. The deadline does not
  cover child start-up or the kill step (about six seconds at most). Nested repeats are refused (RR-03).
- A dataset may contain at most 1,500,000 JSON nodes. Effective capacity: 100,000 cases only at 15 nodes per case or
  fewer; about 17,000 at 87 nodes per case. Highest measured accepted shape 424.2 MiB, below the 512 MiB target (TRD-223).
- Run artifacts can contain sensitive data, depending on `io_mode`. Hashes are not signatures (RR-04, RR-06; OD-29).
- Stored artifacts can be rewritten by anyone with write access; the hashes detect accidental change only (RR-04).
- Redaction is heuristic; exception text is redacted on disk but not in memory (RR-05).
- Results are not safety or correctness certifications.

