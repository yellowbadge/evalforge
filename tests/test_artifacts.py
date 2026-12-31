# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Packaging: local-only files never reach the wheel or the sdist (release hardening).

The test copies the repository into a temporary directory, plants synthetic local-only files
(ProductOS metadata, environment files, run data, caches, virtual environments), builds both
artifacts with ``uv build``, and inspects the archives. Planted values are obviously fake and exist
only in the temporary copy. The test needs ``uv`` on PATH and skips otherwise.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tarfile
import zipfile
from collections.abc import Iterable
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
UV = shutil.which("uv")

# Synthetic local-only files. Relative path -> content (text or bytes). Never real secrets.
PLANTED: dict[str, str | bytes] = {
    "product-ide.json": '{"synthetic": "ProductOS metadata"}',
    "sources.json": '{"synthetic": "ProductOS sources"}',
    ".product-ide/index.sqlite": b"SQLite format 3\x00synthetic",
    ".env": "SYNTHETIC_TOKEN=not-a-real-secret\n",
    "src/evalforge/.env": "SYNTHETIC_TOKEN=not-a-real-secret\n",
    ".evalforge/runs/synthetic-run/summary.json": "{}",
    ".pytest_cache/v/cache/nodeids": "[]",
    ".ruff_cache/CACHEDIR.TAG": "synthetic",
    ".mypy_cache/synthetic.json": "{}",
    ".coverage": b"synthetic coverage data",
    "dist/stale-0.0.0.dev0-py3-none-any.whl": b"stale",
    "build/lib/stale.py": "x = 1\n",
    "src/evalforge/__pycache__/planted.cpython-312.pyc": b"synthetic",
    "tests/__pycache__/planted.cpython-312.pyc": b"synthetic",
    ".venv/pyvenv.cfg": "home = synthetic\n",
}

# Path components and names that must never appear in an artifact.
FORBIDDEN_COMPONENTS = frozenset(
    {
        ".product-ide",
        ".evalforge",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
        "__pycache__",
        ".venv",
        "build",
        "dist",
    }
)
FORBIDDEN_NAMES = frozenset({".env", ".coverage", "product-ide.json", "sources.json"})
FORBIDDEN_SUFFIXES = (".pyc", ".sqlite", ".egg-info")


def _offending(members: Iterable[str]) -> list[str]:
    bad: list[str] = []
    for member in members:
        parts = member.split("/")
        if any(part in FORBIDDEN_COMPONENTS for part in parts):
            bad.append(member)
        elif parts[-1] in FORBIDDEN_NAMES or member.endswith(FORBIDDEN_SUFFIXES):
            bad.append(member)
        elif any(part.endswith(".egg-info") for part in parts):
            bad.append(member)
    return sorted(bad)


def _wheel_members(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        return archive.namelist()


def _sdist_members(path: Path) -> list[str]:
    with tarfile.open(path) as archive:
        return archive.getnames()


def _strip_top(members: list[str]) -> list[str]:
    # sdist members start with "<name>-<version>/"; drop that prefix to compare paths.
    return [member.split("/", 1)[1] for member in members if "/" in member]


@pytest.fixture(scope="module")
def artifacts(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path, Path]:
    if UV is None:
        pytest.skip("uv is not on PATH; the artifact test needs it to build")
    work = tmp_path_factory.mktemp("artifact-check")
    copy = work / "repo"
    shutil.copytree(
        REPO,
        copy,
        ignore=shutil.ignore_patterns(".git", ".venv", "dist", "build", "*.egg-info"),
    )
    for rel, content in PLANTED.items():
        target = copy / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            target.write_bytes(content)
        else:
            target.write_text(content, encoding="utf-8")
    out = work / "out"
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    subprocess.run(
        [UV, "build", "--out-dir", str(out)],
        cwd=copy,
        check=True,
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
    )
    wheels = sorted(out.glob("*.whl"))
    sdists = sorted(out.glob("*.tar.gz"))
    assert len(wheels) == 1 and len(sdists) == 1, (wheels, sdists)
    return copy, wheels[0], sdists[0]


def test_planted_local_only_files_are_absent_from_the_wheel(
    artifacts: tuple[Path, Path, Path],
) -> None:
    _, wheel, _ = artifacts
    assert _offending(_wheel_members(wheel)) == []


def test_planted_local_only_files_are_absent_from_the_sdist(
    artifacts: tuple[Path, Path, Path],
) -> None:
    _, _, sdist = artifacts
    assert _offending(_strip_top(_sdist_members(sdist))) == []


def test_wheel_contains_only_the_package_and_its_metadata(
    artifacts: tuple[Path, Path, Path],
) -> None:
    _, wheel, _ = artifacts
    members = _wheel_members(wheel)
    outside = [m for m in members if not (m.startswith("evalforge/") or ".dist-info/" in m)]
    assert outside == []
    assert not any(m.startswith(("tests/", "examples/", "docs/")) for m in members)


def test_wheel_declares_no_runtime_dependencies(artifacts: tuple[Path, Path, Path]) -> None:
    _, wheel, _ = artifacts
    with zipfile.ZipFile(wheel) as archive:
        metadata_name = next(n for n in archive.namelist() if n.endswith(".dist-info/METADATA"))
        metadata = archive.read(metadata_name).decode("utf-8")
    assert "Requires-Dist:" not in metadata


def test_licence_and_notice_ship_in_both_artifacts(artifacts: tuple[Path, Path, Path]) -> None:
    _, wheel, sdist = artifacts
    wheel_names = _wheel_members(wheel)
    assert any(n.endswith("/LICENSE") or n.endswith("/licenses/LICENSE") for n in wheel_names)
    sdist_names = _strip_top(_sdist_members(sdist))
    assert "LICENSE" in sdist_names and "NOTICE" in sdist_names


def test_sdist_still_carries_tests_and_examples_but_the_wheel_does_not(
    artifacts: tuple[Path, Path, Path],
) -> None:
    _, wheel, sdist = artifacts
    sdist_names = _strip_top(_sdist_members(sdist))
    assert any(n.startswith("tests/") for n in sdist_names)
    assert any(n.startswith("examples/") for n in sdist_names)
    assert not any(n.startswith(("tests/", "examples/")) for n in _wheel_members(wheel))
