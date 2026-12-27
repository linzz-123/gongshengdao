"""Run the partner's synthetic generator with two output path spellings."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np


def measure(generator: Path, output: Path) -> dict:
    """Generate 24 fixtures and report whether each label has an image."""
    subprocess.run(
        [sys.executable, str(generator), "--out", str(output),
         "--seed", "2026", "--count", "24"],
        check=True,
        timeout=180,
    )
    labels = sorted(output.glob("*.json"))
    names = {path.stem for path in labels}
    images = {p.stem for p in output.iterdir() if p.suffix in {".jpg", ".png"}}
    return {
        "folder": output.name,
        "labels": len(labels),
        "images": len(images),
        "missing": sorted(names - images),
        "label_hash": hashlib.sha256(b"".join(p.read_bytes() for p in labels)).hexdigest(),
        "jpg_probe": bool(cv2.imwrite(str(output / "probe.jpg"), np.zeros((16, 16, 3), np.uint8))),
    }


if __name__ == "__main__":
    script = Path("services/ocr/tools/make_synthetic.py").resolve(strict=True)
    with TemporaryDirectory(prefix="gsd-pair-") as tmp:
        if not tmp.isascii():
            raise SystemExit("Set TEMP and TMP to an ASCII directory for the control.")
        rows = [measure(script, Path(tmp) / name) for name in ("plain", "中文")]
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    if rows[0]["label_hash"] != rows[1]["label_hash"]:
        raise SystemExit("Label sets differ.")
    if any(r["missing"] or r["labels"] != 24 or r["images"] != 24 for r in rows):
        raise SystemExit("Incomplete image set.")
