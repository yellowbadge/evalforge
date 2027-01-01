# Security Policy

Status: **Version 0.1.0a1 is a release candidate. It is not published.** Private vulnerability reporting is **not
enabled** on the repository (checked 2027-01-01: the GitHub API reports `enabled: false`). The owner must enable it and
confirm this section before publication (OD-20). Until then there is no confirmed private reporting channel.

## Reporting a vulnerability

Do **not** open a public issue for a security problem, and do not publish details anywhere.

- **Current channel:** none is configured. Report privately only through a channel the project owner has confirmed to
  you directly.
- **Planned channel (not active):** GitHub private vulnerability reporting, reached from the repository's **Security**
  tab through **Report a vulnerability**. This text changes to name it only after the owner enables it and confirms it.
- **Dedicated contact address:** none exists. The owner has not chosen one, and none is published here.

When you report, include:

- the EvalForge version (`evalforge --version`) and your Python version;
- the smallest dataset, configuration, or command that shows the problem, with synthetic data;
- what you expected and what happened.

Do not include real evaluation data, credentials, or run directories from a private project.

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
- **Overclaiming (RR-07).** Results from the configured evaluators do not establish that a system is safe or correct.
- **Dependencies (RR-08).** EvalForge has no runtime dependencies. Development tools are audited in CI with pip-audit.
  The audit must be run again before each release.

## Supported versions

No release has been published. Version 0.1.0a1 is a release candidate. Only the main development branch is maintained
before publication.
