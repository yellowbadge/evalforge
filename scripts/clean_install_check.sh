#!/usr/bin/env bash
# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
#
# Clean install of one built artifact, then the offline demos and (for the sdist) the test suite,
# run against the INSTALLED package. Used by the package-matrix job in .github/workflows/ci.yml.
#
# Usage: scripts/clean_install_check.sh REPO_DIR PYTHON_VERSION wheel|sdist DIST_PARENT RUN_DIR
#   REPO_DIR      the checkout (read only: examples are copied out of the sdist, not used in place)
#   DIST_PARENT   a directory containing dist/ with the built wheel and sdist
#   RUN_DIR       a new, empty-or-absent directory created by this script (never reused)
#
# The check fails if the package is imported from the checkout, a demo fails, the regression
# findings differ from examples/regression_pair/expected_findings.json, or a proxy is used.
# Proxies are pointed at an unreachable port: this blocks proxied network access, not all network
# access. It is not an operating-system network sandbox.
set -euo pipefail

REPO="$1"; PYV="$2"; KIND="$3"; DIST_PARENT="$4"; RUN="$5"
case "$KIND" in wheel|sdist) ;; *) echo "kind must be wheel or sdist" >&2; exit 2 ;; esac
[ ! -e "$RUN" ] || { echo "refusing to reuse existing $RUN" >&2; exit 2; }
mkdir -p "$RUN"

DIST="$DIST_PARENT/dist"
WHEEL=$(ls "$DIST"/*.whl)
SDIST=$(ls "$DIST"/*.tar.gz)

# The sdist is extracted to obtain the examples and, for the sdist leg, the tests.
mkdir "$RUN/sdist-src"
# Run tar from the artifact directory with a relative name: on Windows a drive letter such as
# "D:" in the archive argument is read as a remote host by tar.
(cd "$(dirname "$SDIST")" && tar -xzf "$(basename "$SDIST")" -C "$RUN/sdist-src" --strip-components=1)

uv venv -q "$RUN/venv" --python "$PYV"
if [ -d "$RUN/venv/Scripts" ]; then BIN="$RUN/venv/Scripts"; EXE=".exe"; else BIN="$RUN/venv/bin"; EXE=""; fi
PY="$BIN/python$EXE"
EVF="$BIN/evalforge$EXE"
if [ "$KIND" = wheel ]; then
  uv pip install -q --python "$PY" "$WHEEL"
else
  uv pip install -q --python "$PY" "$SDIST"
fi

# Run from outside the checkout. -I keeps the current directory off sys.path.
cd "$RUN"
"$PY" -I -c "
import evalforge, pathlib, sys
p = pathlib.Path(evalforge.__file__).resolve()
print('imported from', p)
assert 'site-packages' in p.parts, p
assert not str(p).startswith(sys.argv[1]), p
" "$REPO"
"$EVF" --version

export HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 ALL_PROXY=http://127.0.0.1:9
export http_proxy=$HTTP_PROXY https_proxy=$HTTPS_PROXY all_proxy=$ALL_PROXY NO_PROXY= no_proxy=

# Quickstart.
cp -R "$RUN/sdist-src/examples/quickstart" "$RUN/quickstart"
cd "$RUN/quickstart"
"$EVF" config validate
"$EVF" dataset validate dataset.jsonl
"$EVF" run --config evalforge.toml --format json --fail-on error > run.json

# Regression pair: baseline and candidate runs, then compare against the expected findings.
cp -R "$RUN/sdist-src/examples/regression_pair" "$RUN/regression_pair"
cd "$RUN/regression_pair"
"$EVF" run --config baseline.toml --format json > base.json
"$EVF" run --config candidate.toml --format json > cand.json
BASE=$("$PY" -I -c "import json,sys;print(json.load(open(sys.argv[1]))['run_id'])" base.json)
CAND=$("$PY" -I -c "import json,sys;print(json.load(open(sys.argv[1]))['run_id'])" cand.json)
set +e
"$EVF" compare "$BASE" "$CAND" --format json > compare.json
CMP_STATUS=$?
set -e
echo "compare exit status: $CMP_STATUS (1 is expected for a regression)"
"$PY" -I - compare.json "$RUN/sdist-src/examples/regression_pair/expected_findings.json" <<'PYEOF'
import json, sys
got = json.load(open(sys.argv[1]))
want = json.load(open(sys.argv[2]))
norm = lambda fs: sorted((f["code"], f["severity"], sorted(f["case_ids"])) for f in fs)
assert got["exit_status"] == want["exit_status"], (got["exit_status"], want["exit_status"])
assert norm(got["findings"]) == norm(want["findings"]), (norm(got["findings"]), norm(want["findings"]))
print("findings match expected_findings.json")
PYEOF

# Sdist leg only: the full test suite against the installed package (src/ is not on the path).
if [ "$KIND" = sdist ]; then
  unset HTTP_PROXY HTTPS_PROXY ALL_PROXY http_proxy https_proxy all_proxy
  uv pip install -q --python "$PY" "pytest>=9.1.1,<10"
  cd "$RUN/sdist-src"
  "$PY" -m pytest -o pythonpath= -q -p no:cacheprovider
fi
echo "clean install check passed: $KIND, Python $PYV"
