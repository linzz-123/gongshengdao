"""Reproduce GSD-05 in a fresh directory from the frozen Git commit."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

TARGET = "9d0b9e69c919c35c7361c8668d79141feeed7087"
HERE = Path(__file__).resolve().parent
INPUTS = (
    "app",
    "package.json",
    "package-lock.json",
    "vitest.config.mts",
    "tsconfig.json",
    "tsconfig.node.json",
    "tsconfig.web.json",
)


def replay(root: Path, offline: bool) -> None:
    """Run the three public cases without changing the source checkout."""
    archive = root / "source.zip"
    source = root / "source"
    subprocess.run(
        ["git", "archive", "--format=zip", "-o", str(archive), TARGET, "--", *INPUTS],
        check=True,
        timeout=60,
    )
    with zipfile.ZipFile(archive) as files:
        files.extractall(source)
    (source / "tests").mkdir()
    test = "tests/gsd05.test.ts"
    shutil.copyfile(HERE / "gsd05.test.ts", source / test)
    for folder in ("data", "evidence"):
        (root / folder).mkdir()

    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise SystemExit("npm not found")
    install = [
        npm,
        "ci",
        "--ignore-scripts",
        "--no-audit",
        "--no-fund",
        "--include=dev",
    ]
    if offline:
        install.append("--offline")
    subprocess.run(install, cwd=source, check=True, timeout=120)
    env = dict(
        os.environ,
        CI="1",
        TZ="Asia/Shanghai",
        GSD_USER_DATA=str(root / "data"),
        GSD_EVIDENCE_DIR=str(root / "evidence"),
    )
    subprocess.run(
        [
            "node",
            "node_modules/vitest/vitest.mjs",
            "run",
            "--maxWorkers=1",
            "--reporter=json",
            "--outputFile=" + str(root / "vitest.json"),
            test,
        ],
        env=env,
        cwd=source,
        check=True,
        timeout=90,
    )
    report = json.loads((root / "vitest.json").read_text(encoding="utf-8-sig"))
    if report["numTotalTests"] != 3 or report["numPassedTests"] != 3:
        raise SystemExit("Expected all three collection cases to pass.")
    subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / "judge.py")],
        cwd=root,
        check=True,
        timeout=30,
    )
    actual = json.loads((root / "assessment.json").read_text(encoding="utf-8"))
    expected = json.loads((HERE / "service.json").read_text(encoding="utf-8"))
    if actual != expected:
        raise SystemExit("The new assessment differs from service.json.")
    print("PASS: 3 cases, 8 checkpoints. Assessment matches service.json.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline", action="store_true", help="Use a populated npm cache"
    )
    parser.add_argument(
        "--output", type=Path, help="New, empty output path outside the repo"
    )
    args = parser.parse_args()
    if args.output:
        output = args.output.resolve()
        if output.is_relative_to(Path.cwd().resolve()):
            parser.error("--output must be outside the repository")
        output.mkdir(exist_ok=False)
        replay(output, args.offline)
    else:
        with tempfile.TemporaryDirectory(prefix="gsd-sc6-") as temporary:
            replay(Path(temporary), args.offline)
