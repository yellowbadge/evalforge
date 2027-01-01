# Contributing to EvalForge

EvalForge is in alpha (version 0.1.0a1). Read [`DEVELOPMENT_TASKS.md`](DEVELOPMENT_TASKS.md) and the
specifications in [`docs/`](docs/) first. Changes that alter approved requirements or scope need
an approved decision recorded in [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md) first.

## Developer Certificate of Origin (DCO)

External contributions require a DCO sign-off on every commit. Add it with `git commit -s`, which
appends a `Signed-off-by:` trailer. The text of the certificate is at
<https://developercertificate.org>.

CI enforces the sign-off with `scripts/check_dco.py`, in the `dco` job of `.github/workflows/ci.yml`. The
script checks each commit in a pull request for a `Signed-off-by:` line. It does not verify the
certificate's content. The workflow runs on every pull request, and it passed on the release-preparation
pull request (PR #2). The choice of this method for OD-32 is proposed and is awaiting owner confirmation.

## Rules

- Do not commit secrets or real evaluation data. Test data must be synthetic.
- Run `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`, and
  `uv run mypy --strict` before opening a pull request. The CI workflow runs the same commands.
- Keep runtime dependencies at zero unless a new decision approves otherwise (TRD §3.2).
- Report security issues privately through GitHub private vulnerability reporting (Security tab, then
  **Report a vulnerability**), as described in [`SECURITY.md`](SECURITY.md). Do not use public issues or pull requests
  for security problems (OD-20, resolved 2027-01-01).
- The code of conduct is in [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md). Conduct reports go to the enforcement contact
  approved by the owner there (OD-17, resolved 2027-01-01).
