"""Compare independent diagnostics on the same smoke evidence. Reads local aggregate files only."""
import json
from mira.storage import direct
from mira.smoke import ROOT, sha
from mira.audit import require


def inspect(directory):
    manifest = json.loads(direct(directory/"run.json").read_text(encoding="utf8"))
    require(not manifest.get("restarts"), "resumed run")
    require(manifest["status"] == "completed", "unfinished diagnostics")
    require(manifest["prediction_sha256"] == sha(direct(directory/"predictions.json")), "predictions changed")
    require(len(manifest["weights"]) == 9, "missing weights")
    for seed in (17, 43, 91):
        for fold in range(3):
            name = f"cnn-{fold}-{seed}.safetensors"
            require(manifest["weights"][name] == sha(direct(directory/name)), "weight mismatch")
    return manifest


def compare(left, right):
    require(left.resolve() != right.resolve(), "two runs required")
    a,b = inspect(left), inspect(right)
    for key in ("config_sha256", "prediction_sha256", "metrics", "weights", "labels", "groups"):
        require(a[key] == b[key], "replication mismatch: "+key)
    require(a["audit"]["dataset_sha256"] == b["audit"]["dataset_sha256"] or
            (a["audit"].get("content_sha256") and
             a["audit"]["content_sha256"] == b["audit"].get("content_sha256")), "different inputs")
    if "runtime" in a and "runtime" in b:
        require(a["runtime"] == b["runtime"], "runtime mismatch")
    return {"runtime_compared":"runtime" in a and "runtime" in b,
            "revisions":[a["revision"],b["revision"]], "prediction_sha256":a["prediction_sha256"],
            "matching_weights":len(a["weights"]), "matching_metrics":True}


if __name__ == "__main__":
    paths = sorted(path for path in (ROOT/"runs").glob("diagnostics-*")
                   if path.is_dir() and not path.is_symlink())
    if len(paths)<2:
        raise SystemExit("Two diagnostics runs required")
    print(json.dumps(compare(*paths[-2:]), indent=2))
