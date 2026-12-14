"""Pinned Windows Vulkan runtime and public GGUF checkpoints. No authentication."""
import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path

from mira.plan import ROOT
from mira.storage import direct, staging

BASE = ROOT / "data/pilot2"
BIN = BASE / "runtime"
MANIFEST = ROOT / "catalogue/pilot2.json"
MODELS = json.loads(MANIFEST.read_text(encoding="utf8"))
BUILD = "b13171"
ZIP_SHA = "71436f810fce3195ce5f90603184cc14da31f5401c60d1624ef8c723ff74a0cd"
ARCHIVE = BASE / "llama.zip"


def digest(path):
    with direct(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(path, expected):
    if digest(path) != expected:
        raise ValueError(f"Digest mismatch for {path.name}")


def fetch(url, path, expected):
    if not direct(path).exists():
        with staging(path) as tmp:
            subprocess.run(["curl", "-q", "--fail", "--silent", "--show-error", "--location",
                            "--proto", "=https", "--max-time", "3600", "--output", str(tmp), url], check=True)
            check(tmp, expected)
    check(path, expected)


def runtime():
    check(ARCHIVE, ZIP_SHA)
    direct(BIN).mkdir(exist_ok=True)
    names = set()
    with zipfile.ZipFile(ARCHIVE) as z:
        for entry in z.infolist():
            name = entry.filename
            if not re.fullmatch(r"(?:llama-server[.]exe|[\w.-]+[.]dll|LICENSE[\w.-]*)", name):
                continue
            if name in names or entry.file_size > 256_000_000:
                raise ValueError("Unexpected archive layout")
            names.add(name)
            data = z.read(entry)
            path = direct(BIN / name)
            if not path.exists():
                with staging(path) as temp:
                    temp.write_bytes(data)
            check(path, hashlib.sha256(data).hexdigest())
    if names != {p.name for p in BIN.iterdir()} or "llama-server.exe" not in names:
        raise ValueError("Unexpected runtime files")
    return BIN / "llama-server.exe"


if __name__ == "__main__":
    direct(BASE).mkdir(parents=True, exist_ok=True)
    fetch(f"https://github.com/ggml-org/llama.cpp/releases/download/{BUILD}/llama-{BUILD}-bin-win-vulkan-x64.zip",
          ARCHIVE, ZIP_SHA)
    print(runtime())
    for m in MODELS:
        if not re.fullmatch(r"[\w.-]+[.]gguf",m["file"]):
            raise ValueError("Invalid checkpoint filename")
        fetch(f"https://huggingface.co/{m['repo']}/resolve/{m['revision']}/{m['file']}",
              BASE / m["file"], m["sha256"])
        print(m["label"],"verified")
