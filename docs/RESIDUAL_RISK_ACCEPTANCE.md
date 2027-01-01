# Residual Risks for Written Acceptance (RR-01 to RR-08)

Status: **Accepted for the local-first alpha (0.1.0a1), recorded 2027-01-01 at the owner's direction.** Each row in the
acceptance table records the scope of that acceptance. Acceptance does not remove a risk, and it does not clear the
release gates that remain open: name clearance (G-2), private vulnerability reporting (OD-20) and the maintainer contact
(OD-17). See [`docs/RELEASE_STATUS_2026-12-31.md`](RELEASE_STATUS_2026-12-31.md) and
[`docs/NAME_CLEARANCE_CHECKLIST.md`](NAME_CLEARANCE_CHECKLIST.md).

| ID | Residual risk | Evidence today | Open items | Severity (threat model) |
|---|---|---|---|---|
| RR-01 | Targets and custom evaluators run unsandboxed, with the user's privileges | Documented as trusted code in README, SECURITY and CHANGELOG; configuration reading does not import by default (`test_config_validate_does_not_import_the_target`); datasets never trigger imports (`test_dataset_strings_are_never_executed`) | None in code; a user who runs untrusted targets is outside the design | High |
| RR-02 | Timeouts are best-effort; a timed-out thread cannot be stopped | `test_timed_out_target_is_recorded_and_the_run_continues`; `test_timed_out_thread_is_counted_as_possibly_running`; reassessment in PROCESS_ISOLATION_REASSESSMENT | Process isolation is not in 0.1.0a1 (OD-06); documented as best-effort in README, SECURITY and CHANGELOG | High |
| RR-03 | Regex matching can be slow | Rule-based regex checks run in a child process with a 1 s deadline (`src/evalforge/regex_guard.py`; `docs/REGEX_REVIEW.md` §6.1). Regex tests pass on Ubuntu, macOS and Windows in CI at `65fa3f5`. Nested repeats are refused at configuration (`test_nested_repeat_patterns_are_refused_at_configuration`) | Not a sandbox. The child runs with the user's privileges. The deadline does not cover child start-up or kill-and-reap, which is bounded at about 6 s after the deadline | Medium |
| RR-04 | Artifacts can be rewritten by a party with write access, including hashes | `test_one_changed_byte_in_cases_is_detected`; `test_rewriting_cases_and_recomputing_the_hash_is_not_detected` (documented miss) | No signing (OD-29 deferred) | Medium |
| RR-05 | Redaction is heuristic; exception text may contain sensitive data | Pattern and key redaction (`test_each_listed_credential_prefix_is_replaced_and_counted`); target exception text redacted on disk (`test_planted_secret_in_target_error_is_redacted_on_disk_but_not_in_memory`); documented misses (`test_documented_miss_*`) | Unlisted credential formats and unrecognised keys are not redacted; OD-21 applied | Medium |
| RR-06 | Users may store sensitive data in run artifacts | `io_mode` choices; default export and listings exclude I/O (`test_default_export_has_no_case_input_or_output`); `test_io_none_stores_neither_content_nor_io_hashes` | Depends on user choices; documentation in DATA_HANDLING | Medium |
| RR-07 | Users may overclaim evaluation results | Approved footer on reports (`test_footer_appears_exactly_once`); banned-claims scan of source and README (`test_user_facing_text_contains_no_banned_claims`) | The scan checks listed phrases only; user behaviour is outside the tool | Medium |
| RR-08 | Dependencies may gain vulnerabilities after release | No runtime dependencies (`test_runtime_dependencies_are_empty`); pip-audit job in CI passed at `65fa3f5`; filelock 4.6.1 is dev-only | Post-release advisories can appear; development tools and Python itself are outside the runtime set; the audit must be re-run before each release | Medium |

## Acceptance

Accepted by the owner for the local-first alpha (0.1.0a1). The scope of each acceptance is in the Notes column. Any
other use, such as a hosted service or use with untrusted targets, is outside these acceptances.

| ID | Decision (Accept / Reject / Mitigate first) | Accepted by (name) | Date | Notes |
|---|---|---|---|---|
| RR-01 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Local-first alpha. Trusted code only. Documented in README, SECURITY, CHANGELOG and release notes. |
| RR-02 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Timeouts documented as best-effort. Process isolation deferred beyond 0.1.0a1 (OD-06). |
| RR-03 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Child-process guard with 1 s deadline accepted as partial mitigation. Not a sandbox. Deadline excludes start-up and kill-and-reap. |
| RR-04 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Hashes detect accidental change only. Signing deferred (OD-29). |
| RR-05 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Heuristic redaction; documented misses. Users must not rely on it as a guarantee. |
| RR-06 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Depends on `io_mode` choices. See DATA_HANDLING. |
| RR-07 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Results are not safety or correctness certifications. Footer and banned-claims scan in place. |
| RR-08 | Accept | Ronith Bodepudi (owner) | 2027-01-01 | Audit job in CI. Re-run before each release. |

Release (M16) publication remains blocked until the gates outside this table are closed: G-2 name clearance (blocked),
private vulnerability reporting (not enabled), maintainer contact (not set), and the explicit owner approvals listed in
`RELEASE_CHECKLIST.md` §1.

---

**Addendum 2026-12-31 (historical):** the earlier text of RR-03 and RR-08 above is now corrected. RR-08 'audit not yet in
CI' was stale: pip-audit runs in CI. RR-03 now has a bounded child-process implementation (`docs/REGEX_REVIEW.md` §6).

**Addendum 2027-01-01:** RR-01 to RR-08 accepted for the local-first alpha at the owner's direction, with scope as
recorded above. Acceptance fields were filled on that date, not earlier.
