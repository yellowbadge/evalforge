# Name clearance checklist (G-2 gate)

Status: **EvalForge is the project name (owner decision, 2027-01-01). No legal or trademark clearance has been performed
for EvalForge, and none is claimed. G-2 is not cleared, and PyPI publication stays blocked.** The Brindlex candidate
(provisional decision of 2026-12-31) is withdrawn. Sections A to D record the Brindlex checks of 2027-01-01, which used
free public sources only. They are kept as a record. They do not clear EvalForge, and they do not clear Brindlex.
Counsel decides clearance. Nothing here renames the project, registers a name, or uses a paid service.

## Naming conflict for EvalForge (documented 2027-01-01)

- `evalforge` is a published PyPI and npm package for a different project (version 1.0.0, "Framework-agnostic LLM agent
  evaluation harness"; GitHub `heManKuMAR6/evalforge`). This repository's import name and CLI are also `evalforge`.
- Effect: the two projects would both provide a top-level `evalforge` module. They cannot be installed side by side in one
  environment. A user who installs both will get a broken or overwritten import.
- The distribution name `regressionforge` was not found on PyPI (HTTP 404, 2027-01-01). That is not a conflict with the
  index. It is not a clearance either.
- The owner has kept the name `evalforge` for the import and CLI, and `EvalForge` as the project name. No new naming search
  was run for EvalForge in this update.

## Candidate

| Item | Value |
|---|---|
| Candidate name | Brindlex (provisional, withdrawn 2027-01-01; not the project name) |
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
| C1 | USPTO | BRINDLEX and close spellings | **Not completed.** `tmsearch.uspto.gov` answers HTTP 200 but its search is a JavaScript application, so no records were retrieved. A web search restricted to USPTO, WIPO, EUIPO, UK IPO and India domains and Justia (2027-01-01) found no BRINDLEX record. A web search found no BRINDLEX record. Closest marks from third-party trademark sites, not verified against USPTO records: **BRANDLEX** (serial 98241779; Class 42 website design services; application pending; final refusal 2024-08, reconsideration requested 2024-11). **BRILEX** (registration 5658563; a third-party site lists it as cancelled 2025-08-08) | 2027-01-01 | Claude (web search only) |
| C2 | WIPO Global Brand Database | BRINDLEX, all classes | **Not completed.** `www3.wipo.int/branddb/en/` answers HTTP 301 and the search is an interactive application. No results retrieved | 2027-01-01 | Claude (automated probe) |
| C3 | EUIPO eSearch plus | BRINDLEX, classes 9 and 42 | **Not completed.** `euipo.europa.eu/eSearch/` did not respond to an automated request | 2027-01-01 | Claude (automated probe) |
| C4 | UK IPO search | BRINDLEX | **Not completed.** `trademarks.ipo.gov.uk` answered HTTP 403 to an automated request | 2027-01-01 | Claude (automated probe) |
| C5 | India (ipindia public search) | BRINDLEX, classes 9 and 42 | **Not completed.** The public search page loads (HTTP 200) but its results are JavaScript-driven. No results retrieved | 2027-01-01 | Claude (automated probe) |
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
| Name chosen | EvalForge (project name). Import name and CLI stay `evalforge`; distribution stays `regressionforge` |
| Decision (Clear / Reject / Clear with conditions) | Not a clearance decision. Retained without clearance by owner choice |
| Conditions | No PyPI or other index publication until G-2 is cleared by counsel and OD-20 is closed. Naming conflict above is accepted for the GitHub-only alpha only |
| Decided by | Project owner (Ronith Bodepudi) |
| Date | 2027-01-01 |
| Counsel consulted (yes / no / not needed) | No. Counsel review is still required before publication |

## Unresolved items (as of 2027-01-01)

Items 1 to 6 apply to the withdrawn Brindlex candidate. Item 7 applies to EvalForge.

1. C1 to C5: none of the five official registers has been searched with results. Their search pages are interactive, and
   the EUIPO and UK IPO hosts did not respond to automated requests. The owner or counsel must run these searches and
   record the date, query and result count in this table. Required queries: `BRINDLEX`, `BRINDLEY`, `BRINLEX`,
   `BRANDLEX` (for the pending application), and phonetic variants, in classes 9, 42 and 35.
2. C1: confirm the BRANDLEX application and the BRILEX status in the USPTO record. A third-party site is not an authority.
3. B1 to B3 on Linux and Windows, and apt and winget: not checked.
4. D1: domain availability not checked.
5. A4: no history check.
6. Counsel review is required before any decision in section E.
7. EvalForge: no official register (USPTO, WIPO, EUIPO, UK IPO, India) has been searched for EvalForge. Clearance for
   EvalForge is not claimed. Counsel review and those searches are needed before any index publication. Any new search
   is a separate owner decision.

## Gate

G-2 is not cleared for EvalForge. PyPI publication remains blocked. The GitHub-only alpha is not an index publication and
does not depend on a clearance result, but the naming conflict above must be accepted in writing by the owner before any
release note or announcement uses the `evalforge` import or command as a public name. The rename plan is discarded
([`docs/RENAME_PLAN.md`](RENAME_PLAN.md)). The Brindlex candidate patch outside the repository is not applied, is not part
of the release, and is not tested: `~/code/evalforge-audit/rename_brindlex_candidate_2027-01-01.patch`
(sha256 `ef19f0f4a25727446c1d93f295dfe0780b31c3bdd31e1a0ec41f2079e283d2d6`).
