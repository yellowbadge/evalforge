# Rename plan (DISCARDED, not part of the release workflow)

Status: **Discarded on 2027-01-01 by the project owner. The project name EvalForge is final.** Nothing in this plan is
to be executed, and it is not a step toward the 0.1.0a1 release. The distribution name (`regressionforge`), the Python
package (`evalforge`), the CLI, the configuration files and the storage directories keep their current names. The text
below is kept as a record of the options that were considered and of what was checked.

## 1. Current naming (verified 2027-01-01 with `git grep`)

| Item | Current value | Where it lives |
|---|---|---|
| Distribution name | `regressionforge` | `pyproject.toml` (`name`); wheel and sdist file names |
| Import package | `evalforge` | `src/evalforge/` (directory and imports in `src`, `tests`, `scripts`, `examples`) |
| CLI command | `evalforge` | `pyproject.toml` console script; every CLI example in docs and `README.md` |
| Repository | `evalforge` | GitHub `yellowbadge/evalforge` (PR #2 host); earlier badge and clone URLs pointed at `ronith012/evalforge`; corrected to `yellowbadge/evalforge` |
| Tracked-file references | `regressionforge`: 10 files, 20 lines. `evalforge`: 113 files | Whole tree |

## 2. Collisions to resolve first

- `evalforge` is already a published PyPI and npm package (version 1.0.0, a different project). Keeping `evalforge` as the
  import or CLI name conflicts with it on the index and on PATH.
- `regressionforge` is not on PyPI (HTTP 404, 2027-01-01). It is not a conflict for the distribution name.
- Brindlex: `brindlex` is not on PyPI, npm or Homebrew, and no module of that name is installed. Clearance is unresolved
  (see the checklist).

## 3. Steps if the owner approves a new name

1. **Decision.** Owner records the name and decision in section E of the checklist. Counsel review is recorded if used.
2. **Inventory.** Run `git grep -n -i 'evalforge\|regressionforge'` and classify each hit: package path, import, CLI,
   logger name, config file (`evalforge.toml`), run directory (`.evalforge/`), report footer and schema text, environment
   variables, CI job names, examples, and prose. Record the classification in a table before any edit.
3. **Package and import.** Rename `src/evalforge/` to the new package path. Update every import in `src`, `tests`,
   `scripts` and `examples`. Update `pyproject.toml` (`name`, `packages`, sdist allowlist, console script).
4. **CLI.** Change the console script name. Update every CLI example, the CLI reference and the `--version` test.
5. **Configuration and run-store names.** Decide whether `evalforge.toml` and `.evalforge/` change. Any change alters
   the gitignore and documented paths. Existing run directories are not migrated; document that.
6. **Docs and README.** Update the title, badges, install commands, and the release notes. Keep the historical milestone
   records unchanged, with a note that the name changed.
7. **Tests.** Update the artifact tests (wheel and sdist names), the clean-install harness (`scripts/clean_install_check.py`
   expects the package name and the CLI), the traceability and documentation tests, and the banned-claims scan.
8. **Lock and build.** Run `uv lock` and `uv lock --check`. Build the wheel and sdist. Run `scripts/check_artifacts.py`.
9. **Gates.** Run the full gate set once on the renamed tree (see `docs/RELEASE_STATUS_2026-12-31.md` §15 for the list).
10. **Repository name.** Renaming the GitHub repository is a separate owner action. It changes remote URLs, the README
    badge links, and the CI badge. Do not do it without approval.
11. **Index name.** Publication is a separate owner action and requires G-2, PVR and the contact decision.

## 4. What this plan does not do

- It does not rename anything.
- It does not register a name, reserve a name on an index, or use a paid clearance service.
- It does not change repository settings or the GitHub repository name.
