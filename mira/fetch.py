"""Fetch public pinned local model data only. No hub token, executable downloads or uploads."""
import subprocess
from mira.storage import direct, staging

from mira.smoke import ROOT, SOURCES, artifact, sha

ALLOWED = {"model.safetensors", "config.json", "tokenizer_config.json",
           "special_tokens_map.json", "generation_config.json", "tokenizer.json"}


def fetch(source):
    key = source["key"]
    if key not in ("135M", "360M") or source["model_id"] != f"HuggingFaceTB/SmolLM2-{key}-Instruct":
        raise ValueError("Outside the reviewed cohort")
    if set(source["sha256"]) != ALLOWED or len(source["revision"]) != 40 or not all(
            c in "0123456789abcdef" for c in source["revision"]):
        raise ValueError("Unexpected source manifest")
    directory = direct(ROOT / "data/weights" / key)
    directory.mkdir(parents=True, exist_ok=True)
    if directory.resolve() != directory:
        raise ValueError("Refusing redirected destination")
    for name, digest in source["sha256"].items():
        path = directory / name
        if path.is_symlink():
            raise ValueError("Symlink refused")
        if path.exists():
            if sha(path) != digest:
                raise ValueError(f"Existing artifact mismatch: {name}")
            continue
        link = f"https://huggingface.co/{source['model_id']}/resolve/{source['revision']}/{name}"
        with staging(path) as temp:
            with temp.open("wb") as stream:
                subprocess.run(["curl", "-q", "--proto", "=https", "--location", "--silent",
                                "--show-error", "--fail", "--max-time", "2400", link],
                               stdout=stream, check=True)
            if sha(temp) != digest:
                raise ValueError(f"Download mismatch: {name}")
    artifact(source)


if __name__ == "__main__":
    for entry in SOURCES:
        fetch(entry)
