# Security reporting setup (instructions only; not configured)

Status: **Recommended, not configured.** This document does not change repository settings. The owner decides the
reporting channel (OD-20) and the maintainer contact (OD-17). No email address is written here.

## Recommendation

Use GitHub private vulnerability reporting (PVR) as the single reporting channel for this repository. It keeps reports
out of public issues, needs no personal address in the repository, and is available on public repositories.

## Owner steps (in GitHub, for the repository owner)

1. Open the repository on GitHub and go to **Settings**.
2. Under **Security**, open **Advisories** or **Code security**, and enable **Private vulnerability reporting**.
3. Confirm that `SECURITY.md` names PVR as the channel (it should point to the repository's **Security** tab, then
   **Report a vulnerability**). Edit wording only after the owner confirms.
4. Decide the maintainer contact for non-security conduct matters (OD-17). If an email is wanted, the owner chooses
   an address that is not personal, or a role address; it is then added to `CODE_OF_CONDUCT.md` and `SECURITY.md`
   by a reviewed change.
5. Record the completed setting, date and person in `docs/RELEASE_STATUS_2026-12-31.md` (section "Owner actions") or
   the successor record.

## Verification after enabling (manual)

- Open the repository's **Security** tab as a signed-out or non-member account (or ask a reviewer) and confirm that the
  **Report a vulnerability** action is visible.
- Do not file a test report on the real repository. If a test is needed, use a separate test repository.

## Not decided here

- Whether a security mailing address exists (OD-17). Not created.
- Any response-time commitment. Not stated.
