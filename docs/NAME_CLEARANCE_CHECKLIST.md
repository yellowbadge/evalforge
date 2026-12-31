# Name clearance checklist (G-2 gate)

Status: **G-2 is blocked until the owner records a cleared name.** Brindlex is the provisional preferred candidate
(decision of 2026-12-31). Nothing here renames the project, registers a name, or uses a paid service. Free public
registers and package indexes only. A clean result from this checklist is not legal clearance; counsel decides that.

## Candidate

| Item | Value |
|---|---|
| Candidate name | Brindlex (provisional) |
| Distribution name (PyPI, normalised) | `brindlex` |
| Import name | `brindlex` |
| CLI name | `brindlex` |
| Current project name | `regressionforge` (distribution), `evalforge` (import and CLI, in the repository) |

## A. Distribution (package indexes)

| # | Check | Method (free) | Result | Date | Checked by |
|---|---|---|---|---|---|
| A1 | PyPI name free | `https://pypi.org/project/brindlex/` returns 404 | | | |
| A2 | PyPI name normalisation variants (`brind-lex`, `brind_lex`) | same | | | |
| A3 | npm name free (if a JS port is ever planned) | `npm view brindlex` | | | |
| A4 | Name not on a deprecated or squatted list | PyPI project history on A1 | | | |
| A5 | Reserve-by-publish is NOT done here | (publication is blocked by G-2) | n/a | | |

## B. Import and CLI

| # | Check | Method (free) | Result | Date | Checked by |
|---|---|---|---|---|---|
| B1 | Import name does not shadow a common module | `python -c "import brindlex"` in a clean environment | | | |
| B2 | No common command of the same name on PATH on macOS, Linux, Windows | `command -v brindlex` and `where brindlex` on each OS | | | |
| B3 | Homebrew / apt / winget package names not already taken for a CLI of this name | each index's search | | | |

## C. Brand and trademark (free registers)

| # | Register | Search terms | Result | Date | Checked by |
|---|---|---|---|---|---|
| C1 | USPTO (TESS successor search, free) | BRINDLEX; BRINDLEX-like spellings | | | |
| C2 | WIPO Global Brand Database | BRINDLEX, all classes, all designations | | | |
| C3 | EUIPO eSearch plus | BRINDLEX, class 9 and 42 | | | |
| C4 | UK IPO search | BRINDLEX | | | |
| C5 | India (ipindia public search) | BRINDLEX; Indian classes 9 and 42 | | | |
| C6 | Common-law use: web, GitHub, app stores | exact and near matches | | | |

Earlier evidence (2026-12-31, WIPO and Alexandria tooling): WIPO returned zero records for BRINDLEX in IN, US, EM and WO
at that time. The India coverage was last updated 2025-02-18 for IN. That result must be repeated on the registers
above and recorded with the date, not inferred from this summary.

## D. Domains, organisations and handles

| # | Check | Method | Result | Date | Checked by |
|---|---|---|---|---|---|
| D1 | Domain names (.dev, .org, .io) | registrar lookup (free WHOIS-style check) | | | |
| D2 | GitHub organisation or user name | `https://github.com/brindlex` | | | |

## E. Decision record (owner fills in; blank until decided)

| Field | Value |
|---|---|
| Name chosen | |
| Decision (Clear / Reject / Clear with conditions) | |
| Conditions | |
| Decided by | |
| Date | |
| Counsel consulted (yes / no / not needed) | |

## Gate

G-2 remains blocked until section E is complete. Publication, renaming the repository, and PyPI upload are all
downstream of G-2.
