# Security Policy

Status: **GitHub source alpha, version 0.1.0a1. Not published to any package index.** Private vulnerability reporting is
**enabled** on the repository (verified 2027-01-01: the GitHub API reports `enabled: true`).

## Reporting a vulnerability

Report privately. Do **not** open a public issue, pull request or discussion for a security problem, and do not publish
details anywhere.

1. Open the repository's **Security** tab.
2. Choose **Report a vulnerability**.

This is GitHub private vulnerability reporting. Your report is a private GitHub Security Advisory, visible to you and to
the repository maintainers. No email address is used for security reports.

When you report, include:

- the EvalForge version (`evalforge --version`) and your Python version;
- the smallest dataset, configuration, or command that shows the problem, with synthetic data;
- what you expected and what happened.

Do not include real evaluation data, credentials, or run directories from a private project.

Conduct concerns (harassment or other unacceptable behaviour, not security issues) go to the contact in
[`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

## Residual limitations in 0.1.0a1

These limitations are accepted for the local-first alpha. The owner's decisions are recorded in
[`docs/RESIDUAL_RISK_ACCEPTANCE.md`](docs/RESIDUAL_RISK_ACCEPTANCE.md). The threat model is in
[`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md).

- **Trusted code (RR-01).** Targets and custom evaluators are trusted code. They run with your privileges and are not
  sandboxed.
- **Timeouts (RR-02).** Timeouts are best-effort. A timed-out target is recorded as an error, but it is not stopped.
  Process isolation is not part of this release (OD-06).
- **Regular expressions (RR-03).** Rule-based regex checks run in a child process with a 1-second deadline. The child
  runs with your privileges. The deadline does not cover child start-up or the kill-and-reap step, which is bounded at
  about six seconds after the deadline. This is not a sandbox.
- **Dataset size (TRD-223).** A dataset may contain at most 1,500,000 JSON nodes (values, keys and containers). This is
  a complexity limit, not a memory guarantee. At 15 nodes per case or fewer, the limit allows 100,000 cases. The highest
  measured accepted shape peaked at 424.2 MiB, below the 512 MiB benchmark target.
- **Artifacts (RR-04).** Hashes detect accidental change. Anyone with write access can rewrite a run and recompute its
  hashes. Artifacts are not signed (OD-29).
- **Redaction (RR-05).** Redaction is heuristic. It removes common credential formats and does not guarantee that
  sensitive text is removed.
- **Sensitive data in runs (RR-06).** Run artifacts can contain case inputs and outputs, depending on the `io_mode`
  chosen. Review [`docs/DATA_HANDLING.md`](docs/DATA_HANDLING.md) before storing sensitive data.
- **Overclaiming (RR-07).** Results from the configured evaluators do not show that a system meets any safety or
  correctness requirement beyond those checks.
- **Dependencies (RR-08).** EvalForge has no runtime dependencies. Development tools are audited in CI with pip-audit.
  The audit must be run again before each release.

## Supported versions

Version 0.1.0a1 is the only alpha release. It is supported on a best-effort basis. There is no compatibility promise
before a stable release. Security fixes are made on the main branch.
