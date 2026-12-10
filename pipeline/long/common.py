"""Shared helpers for the long-form (Remotion) pipeline. Keys are read from the environment only — never written anywhere."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # repo root (this file is pipeline/long/common.py)
WORK = ROOT / "work"
PUBLIC = ROOT / "remotion" / "public"


def env(name: str) -> str:
    v = os.environ.get(name, "")
    if not v:
        sys.exit(f"Environment variable {name} is not set.")
    return v


def load_json(p: Path):
    return json.loads(Path(p).read_text())


def save_json(p: Path, data) -> None:
    Path(p).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(out.strip())


def run(cmd: list[str], **kw) -> None:
    print("+", " ".join(map(str, cmd)))
    subprocess.run(list(map(str, cmd)), check=True, **kw)
