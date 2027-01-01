# Name clearance checklist (G-2 gate)

Status: **G-2 is blocked. Clearance is unresolved.** Brindlex is the provisional preferred candidate (decision of
2026-12-31). The checks below were run on 2027-01-01 with free public sources only. They show that the package names
are free and that no exact trademark record was found by the searches that could be run. They do not clear the name.
Counsel decides clearance. Nothing here renames the project, registers a name, or uses a paid service.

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
| A1 | PyPI name free | `GET https://pypi.org/pypi/brindlex/json` | Not registered (HTTP 404) | 2027-01-01 | Claude (automated, at owner's direction) |
| A2 | PyPI normalisation variants | same, for `brind-lex`, `brindlex-ai`, `brindlex_ai` | All HTTP 404. `brind_lex` normalises to `brind-lex` and was not queried separately | 2027-01-01 | Claude (automated) |
| A3 | npm name free | `GET https://registry.npmjs.org/brindlex` | Not registered (HTTP 404) | 2027-01-01 | Claude (automated) |
| A4 | Deprecated or squatted name history | PyPI and npm project history | Not checked. A 404 shows no current project and does not show whether the name was used before | n/a | n/a |
| A5 | Reserve-by-publish is NOT done here | (publication is blocked by G-2) | n/a | n/a | n/a |

Note for the rename decision: the name `evalforge`, which the repository uses for its import and CLI, is already taken on
PyPI and npm by a different project (`evalforge` 1.0.0, "Framework-agnostic LLM agent evaluation harness"; GitHub
homepage `heManKuMAR6/evalforge`). Any name that keeps `evalforge` for the import or CLI collides with it.

## B. Import and CLI

| # | Check | Method (free) | Result | Date | Checked by |
|---|---|---|---|---|---|
| B1 | Import name does not shadow an installed module | `importlib.util.find_spec('brindlex')` under `python -I` on macOS | No module found (`None`). Not checked on Linux or Windows | 2027-01-01 | Claude (automated) |
| B2 | No command of the same name on PATH | `command -v brindlex` on macOS | Not on PATH. Not checked on Linux or Windows (`where brindlex`) | 2027-01-01 | Claude (automated) |
| B3 | Homebrew / apt / winget names not taken for a CLI of this name | `brew info brindlex` (Homebrew formula and cask); apt and winget not available on this machine | Homebrew: no formula and no cask named `brindlex`. apt: not checked. winget: not checked | 2027-01-01 | Claude (automated) |

## C. Brand and trademark (free registers)

| # | Register | Search terms | Result | Date | Checked by |
|---|---|---|---|---|---|
| C1 | USPTO | BRINDLEX and close spellings | **Not completed.** The interactive USPTO search was not run. A web search found no BRINDLEX record. Closest marks from third-party trademark sites, not verified against USPTO records: **BRANDLEX** (serial 98241779; Class 42 website design services; application pending; final refusal 2024-08, reconsideration requested 2024-11). **BRILEX** (registration 5658563; a third-party site lists it as cancelled 2025-08-08) | 2027-01-01 | Claude (web search only) |
| C2 | WIPO Global Brand Database | BRINDLEX, all classes | **Not completed.** Interactive register; not queried | n/a | n/a |
| C3 | EUIPO eSearch plus | BRINDLEX, classes 9 and 42 | **Not completed** | n/a | n/a |
| C4 | UK IPO search | BRINDLEX | **Not completed.** A web search returned UK journal entries that do not match BRINDLEX | n/a | n/a |
| C5 | India (ipindia public search) | BRINDLEX, classes 9 and 42 | **Not completed** | n/a | n/a |
| C6 | Common-law use: web, GitHub, app stores | exact and near matches | No exact BRINDLEX company, product or repository found. Near matches only: Brillex (G2 listing, data management), Brandix Soft (UK software firm), GEDEX by Brindys Software (legal case management), a GitLab project `brotlex`. Web search coverage is limited | 2027-01-01 | Claude (web search only) |

Earlier evidence (2026-12-31, WIPO and Alexandria tooling): WIPO returned zero records for BRINDLEX in IN, US, EM and WO
at that time. That result was not repeated on 2027-01-01 and is not relied on here.

## D. Domains, organisations and handles

| # | Check | Method | Result | Date | Checked by |
|---|---|---|---|---|---|
| D1 | Domain names (.dev, .org, .io) | registrar lookup | **Not completed** (no free WHOIS check run in this session) | n/a | n/a |
| D2 | GitHub user or organisation name | `GET https://github.com/brindlex` | HTTP 404 (no user or organisation found at that name) | 2027-01-01 | Claude (automated) |

## E. Decision record (owner fills in; blank until decided)

| Field | Value |
|---|---|
| Name chosen | |
| Decision (Clear / Reject / Clear with conditions) | |
| Conditions | |
| Decided by | |
| Date | |
| Counsel consulted (yes / no / not needed) | |

## Unresolved items (as of 2027-01-01)

1. C2 to C5: the WIPO, EUIPO, UK IPO and India registers have not been searched. The USPTO search (C1) has not been run
   directly. Run these on the owner's instruction, or ask counsel to run them.
2. C1: confirm the BRANDLEX application and the BRILEX status in the USPTO record. A third-party site is not an authority.
3. B1 to B3 on Linux and Windows, and apt and winget: not checked.
4. D1: domain availability not checked.
5. A4: no history check.
6. Counsel review is required before any decision in section E.

## Gate

G-2 remains blocked until section E is complete. Publication, renaming the repository, and PyPI upload are all
downstream of G-2. The rename plan is in [`docs/RENAME_PLAN.md`](RENAME_PLAN.md). It is not executed.
