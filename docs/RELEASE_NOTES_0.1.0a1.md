# EvalForge 0.1.0a1 (release candidate, not published)

Status: **Draft. Not published.** No tag, package-index release or GitHub release exists. The distribution name is not
cleared (gate G-2). Private vulnerability reporting is not enabled (OD-20).

## What this release does

EvalForge runs a Python function (the target) over cases you provide, checks each output with evaluators, stores the run
on disk, and compares runs to find regressions. It runs locally. It has no third-party runtime dependencies and makes no
network calls.

- Datasets in JSON and JSONL, validated before any run. Size, line, case, nesting and string limits apply.
- A target interface with best-effort timeouts, built-in evaluators, and custom evaluators (trusted code only).
- Run storage with integrity hashes, and a reader.
- Text and JSON reports with a fixed footer.
- Run comparison and regression findings, with explicit refusals and exit statuses.
- The `evalforge` command line and the Python API.

## Limits (read before use)

These limits are accepted for the alpha. The full list is in [`SECURITY.md`](../SECURITY.md) and
[`docs/RESIDUAL_RISK_ACCEPTANCE.md`](RESIDUAL_RISK_ACCEPTANCE.md).

- **Trusted code only.** Targets and custom evaluators run with your privileges and are not sandboxed (RR-01).
- **Best-effort timeouts.** A timed-out target is recorded as an error and is not stopped. Process isolation is not in
  this release (RR-02).
- **Regular expressions.** Rule-based regex checks run in a child process with a 1-second deadline. This is not a
  sandbox. The deadline does not cover child start-up or the kill step (RR-03).
- **Dataset size.** A dataset may contain at most 1,500,000 JSON nodes. This is a complexity limit, not a memory
  guarantee. At 15 nodes per case or fewer the cap allows 100,000 cases. At about 87 nodes per case it allows about
  17,000. The highest measured accepted shape peaked at 424.2 MiB, below the 512 MiB benchmark target. Measurements are in
  `docs/PERFORMANCE_MEASUREMENT.md` (TRD-223).
- **Artifacts.** Hashes detect accidental change. Anyone with write access can rewrite a run and recompute its hashes.
  Artifacts are not signed (RR-04).
- **Redaction.** Heuristic. It removes common credential formats and does not guarantee removal (RR-05).
- **Sensitive data.** Run artifacts can contain case inputs and outputs, depending on `io_mode` (RR-06).
- **Results are not certifications.** An evaluation result does not establish that a system is safe, correct or reliable
  in general (RR-07).
- **Dependencies.** No runtime dependencies. The development audit (pip-audit) runs in CI and must be re-run before each
  release (RR-08).

## Verification

Results are recorded in `docs/RELEASE_STATUS_2026-12-31.md` and the CI runs linked from the pull request. CI results
apply only to the commit they ran on.

## Not in this release

- No package-index publication, tag or GitHub release. These need separate owner approval after gates G-2, OD-20 and
  OD-17 are closed.
- No process isolation, artifact signing, or sandboxing of targets.
- No compatibility promise. This is an alpha.

## Changes since the last milestone record

See [`CHANGELOG.md`](../CHANGELOG.md), section 0.1.0a1.
