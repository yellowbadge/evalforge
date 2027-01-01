# Security reporting setup (configured 2027-01-01)

Status: **Configured.** GitHub private vulnerability reporting (PVR) is enabled on `yellowbadge/evalforge`. The public
policy is in the root [`SECURITY.md`](../SECURITY.md). The owner decided the reporting channel (OD-20) and the public
conduct contact (OD-17). The conduct contact is in [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md). No security email address
is published.

## Verification record

| Date | Check | Result |
|---|---|---|
| 2027-01-01 (before enabling) | `gh api repos/yellowbadge/evalforge/private-vulnerability-reporting` | `{"enabled": false}` |
| 2027-01-01 (after enabling, owner) | same read-only request | `{"enabled": true}` |

## What reporters do

1. Open the repository's **Security** tab.
2. Choose **Report a vulnerability**.

Reports are private GitHub Security Advisories, visible to the reporter and to the repository maintainers. Do not file
a test report on the real repository.

## Manual check (recommended after any settings change)

- Open the **Security** tab as a signed-out or non-member account, or ask a reviewer, and confirm that **Report a
  vulnerability** is visible.
- Re-run the read-only API check above and record the result here.

## Not decided here

- Any response-time commitment. None is stated.
- Repository security features (secret scanning, push protection, Dependabot security updates). These are separate
  owner decisions and are not changed by this document.
