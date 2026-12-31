#!/usr/bin/env python3
# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Clean install of one built artifact, then offline demos and the installed-package tests (sdist).

Used by the package-matrix job in .github/workflows/ci.yml. Standard library only.

Usage:
  python scripts/clean_install_check.py --repo REPO --python 3.11 --kind {wheel,sdist} \
      --dist DIST_DIR --run RUN_DIR

RUN_DIR must not exist; it is created here. Everything the check writes goes under RUN_DIR.
Paths are handled with pathlib and passed to subprocess as argument lists, so no shell is involved
and Windows drive letters are not reinterpreted. The sdist is extracted with member validation: no
absolute names, no parent-directory parts, no links, devices or backslashes, and every member must
stay inside the extraction directory.

The check fails if the package is imported from the repository checkout, a demo fails, the
regression findings differ from examples/regression_pair/expected_findings.json, or the test suite
fails. Proxy variables point at an unreachable address, which blocks proxied network access; this is
not an operating-system network sandbox.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tarfile
from collections.abc import Sequence
from pathlib import Path

PROXY_VARS: tuple[str, ...] = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")
BLOCKED_PROXY = "http://127.0.0.1:9"
COMPARE_EXPECTED_STATUS = 1  # the seeded regression exits 1; this is the documented demo outcome


class CheckError(RuntimeError):
    """A clean-install check failed; the message says which step and why."""


def step(message: str) -> None:
    print(f"== {message}", flush=True)


def run(
    cmd: Sequence[str | Path],
    cwd: Path,
    env: dict[str, str] | None = None,
    *,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    args = [str(part) for part in cmd]
    proc = subprocess.run(
        args,
        cwd=cwd,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if check and proc.returncode != 0:
        tail = (proc.stdout + proc.stderr)[-3000:]
        raise CheckError(f"{Path(args[0]).name} exited {proc.returncode} in {cwd}:\n{tail}")
    return proc


def safe_extract_sdist(archive: Path, destination: Path) -> Path:
    """Extract an sdist (one top-level directory) into a new directory, validating every member."""
    if destination.exists():
        raise CheckError(f"refusing to reuse {destination}")
    destination.mkdir(parents=True)
    root = destination.resolve()
    with tarfile.open(archive, "r:gz") as tar:
        members = tar.getmembers()
        top_names: set[str] = set()
        for member in members:
            name = member.name
            if "\\" in name or name.startswith("/") or name.startswith("~"):
                raise CheckError(f"unsafe member name in sdist: {name!r}")
            parts = Path(name).parts
            if any(part in ("..", "") for part in parts) or ":" in parts[0]:
                raise CheckError(f"unsafe member path in sdist: {name!r}")
            if member.issym() or member.islnk() or member.isdev():
                raise CheckError(f"link or device in sdist is not allowed: {name!r}")
            if not (member.isreg() or member.isdir()):
                raise CheckError(f"unexpected member type in sdist: {name!r}")
            target = (root / name).resolve()
            if target != root and root not in target.parents:
                raise CheckError(f"member escapes the extraction directory: {name!r}")
            top_names.add(parts[0])
        if len(top_names) != 1:
            raise CheckError(f"sdist must have one top-level directory, found {sorted(top_names)}")
        for member in members:
            parts = Path(member.name).parts
            if len(parts) == 1:
                continue  # the top-level directory entry itself
            member.name = str(Path(*parts[1:]))
            tar.extract(member, root, set_attrs=False)
    return root


def venv_paths(venv: Path) -> tuple[Path, Path]:
    bindir = venv / ("Scripts" if os.name == "nt" else "bin")
    suffix = ".exe" if os.name == "nt" else ""
    return bindir / f"python{suffix}", bindir / f"evalforge{suffix}"


def demo_environment() -> dict[str, str]:
    env = dict(os.environ)
    for name in PROXY_VARS:
        env[name] = BLOCKED_PROXY
        env[name.lower()] = BLOCKED_PROXY
    env["NO_PROXY"] = ""
    env["no_proxy"] = ""
    return env


def quiet_environment() -> dict[str, str]:
    env = dict(os.environ)
    for name in PROXY_VARS:
        env.pop(name, None)
        env.pop(name.lower(), None)
    return env


def check_import_location(py: Path, run_dir: Path, repo: Path) -> None:
    code = (
        "import evalforge, pathlib, sys\n"
        "p = pathlib.Path(evalforge.__file__).resolve()\n"
        "print(p)\n"
        "repo = pathlib.Path(sys.argv[1]).resolve()\n"
        "ok = 'site-packages' in p.parts and repo not in p.parents and p != repo\n"
        "sys.exit(0 if ok else 3)\n"
    )
    proc = run([py, "-I", "-c", code, repo], cwd=run_dir, check=False)
    print(proc.stdout.strip(), flush=True)
    if proc.returncode != 0:
        raise CheckError(f"evalforge was not imported from site-packages: {proc.stdout.strip()}")


def normalise_findings(findings: list[dict[str, object]]) -> list[tuple[str, str, tuple[str, ...]]]:
    result: list[tuple[str, str, tuple[str, ...]]] = []
    for finding in findings:
        case_ids = finding.get("case_ids", [])
        if not isinstance(case_ids, list):
            raise CheckError("finding case_ids is not a list")
        result.append(
            (
                str(finding["code"]),
                str(finding["severity"]),
                tuple(sorted(str(c) for c in case_ids)),
            )
        )
    return sorted(result)


def run_demos(cli: Path, sdist_src: Path, run_dir: Path, env: dict[str, str]) -> None:
    step("quickstart: config validate, dataset validate, run")
    quick = run_dir / "quickstart"
    shutil.copytree(sdist_src / "examples" / "quickstart", quick)
    run([cli, "config", "validate"], cwd=quick, env=env)
    run([cli, "dataset", "validate", "dataset.jsonl"], cwd=quick, env=env)
    run(
        [cli, "run", "--config", "evalforge.toml", "--format", "json", "--fail-on", "error"],
        cwd=quick,
        env=env,
    )

    step("regression pair: baseline and candidate runs, then compare")
    pair = run_dir / "regression_pair"
    shutil.copytree(sdist_src / "examples" / "regression_pair", pair)
    runs: list[str] = []
    for config in ("baseline.toml", "candidate.toml"):
        proc = run([cli, "run", "--config", config, "--format", "json"], cwd=pair, env=env)
        runs.append(str(json.loads(proc.stdout)["run_id"]))
    compare = run(
        [cli, "compare", runs[0], runs[1], "--format", "json"], cwd=pair, env=env, check=False
    )
    if compare.returncode != COMPARE_EXPECTED_STATUS:
        raise CheckError(
            f"compare exit status {compare.returncode}, expected {COMPARE_EXPECTED_STATUS}"
        )
    got = json.loads(compare.stdout)
    want = json.loads(
        (sdist_src / "examples" / "regression_pair" / "expected_findings.json").read_text("utf-8")
    )
    if got["exit_status"] != want["exit_status"]:
        raise CheckError(f"exit_status {got['exit_status']!r} != {want['exit_status']!r}")
    if normalise_findings(got["findings"]) != normalise_findings(want["findings"]):
        raise CheckError("findings differ from expected_findings.json")
    print(
        f"findings match expected_findings.json: {normalise_findings(want['findings'])}", flush=True
    )


def run_installed_tests(py: Path, sdist_src: Path, run_dir: Path) -> None:
    step("installed-package test suite (sdist tests, src/ not on the path)")
    run(
        ["uv", "pip", "install", "-q", "--python", py, "pytest>=9.1.1,<10"],
        cwd=run_dir,
        env=quiet_environment(),
    )
    proc = run(
        [py, "-m", "pytest", "-o", "pythonpath=", "-q", "-p", "no:cacheprovider"],
        cwd=sdist_src,
        env=quiet_environment(),
        check=False,
    )
    print(proc.stdout[-1500:], flush=True)
    if proc.returncode != 0:
        raise CheckError(f"installed-package tests failed (exit {proc.returncode})")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument(
        "--python", required=True, help="Python version for the new venv, e.g. 3.11"
    )
    parser.add_argument("--kind", choices=("wheel", "sdist"), required=True)
    parser.add_argument(
        "--dist", type=Path, required=True, help="directory with the built wheel and sdist"
    )
    parser.add_argument("--run", type=Path, required=True, help="new directory to create")
    args = parser.parse_args(argv)

    try:
        if args.run.exists():
            raise CheckError(f"refusing to reuse existing {args.run}")
        args.run.mkdir(parents=True)
        run_dir = args.run.resolve()
        repo = args.repo.resolve()

        wheels = sorted(args.dist.glob("*.whl"))
        sdists = sorted(args.dist.glob("*.tar.gz"))
        if len(wheels) != 1 or len(sdists) != 1:
            raise CheckError(f"expected one wheel and one sdist in {args.dist}")
        artifact = wheels[0] if args.kind == "wheel" else sdists[0]

        step(f"extract sdist with member validation ({args.kind} leg, Python {args.python})")
        sdist_src = safe_extract_sdist(sdists[0], run_dir / "sdist-src")

        step("create venv and install the artifact")
        venv = run_dir / "venv"
        run(
            ["uv", "venv", "-q", venv, "--python", args.python],
            cwd=run_dir,
            env=quiet_environment(),
        )
        py, cli = venv_paths(venv)
        run(
            ["uv", "pip", "install", "-q", "--python", py, artifact],
            cwd=run_dir,
            env=quiet_environment(),
        )

        step("check the import location (must be site-packages, not the checkout)")
        check_import_location(py, run_dir, repo)
        run([cli, "--version"], cwd=run_dir, env=quiet_environment())

        run_demos(cli, sdist_src, run_dir, demo_environment())
        if args.kind == "sdist":
            run_installed_tests(py, sdist_src, run_dir)
    except CheckError as exc:
        print(f"CLEAN INSTALL CHECK FAILED: {exc}", file=sys.stderr, flush=True)
        return 1
    print(f"clean install check passed: {args.kind}, Python {args.python}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
