"""Custodian-side audit of opaque study grouping IDs. No raw answers or model files."""
import argparse
import json
import re
from pathlib import Path
import sys
from collections import defaultdict

# Unknown panels must hold out entire source revisions. One unseen sibling and
# one unseen family are separate experiments with independent manifests.
KNOWN = {"train", "development", "calibration", "final", "environment_final"}
UNKNOWN = {"unknown_validation", "unknown_final"}
GROUPS = ("template", "parent", "duplicate_cluster", "session", "conversation", "project")


def audit_groups(records, planned):
    """Validate a complete balanced study design before collecting any responses.

    All grouping labels must be assigned by the custodian, including cross-domain
    near-duplicate clusters. Use null for inapplicable projects or conversations.
    Run only in the custodian environment. Never export per-row final metadata.
    """
    seen = set()
    assignments = {}
    domains = defaultdict(set)
    models = defaultdict(set)
    panel = defaultdict(set)
    parents, prompts, digests = {}, {}, {}
    planned = [tuple(cell) for cell in planned]
    if not planned or len(planned) != len(set(planned)):
        raise ValueError("missing or duplicated planned cells")
    for row in records:
        split = row["split"]
        if split not in KNOWN | UNKNOWN:
            raise ValueError("unknown partition")
        for name in ("sample", "source", "task_family", "template", "parent", "duplicate_cluster",
                     "session", "variant", "environment", "repeat"):
            if not isinstance(row[name], str) or not row[name].strip():
                raise ValueError("missing opaque identifier: "+name)
        if row["sample"] in seen:
            raise ValueError("reused sample")
        seen.add(row["sample"])
        parent = row["parent"]
        meaning = row["task_family"], row["template"]
        if parents.setdefault(parent, meaning) != meaning:
            raise ValueError("inconsistent parent")
        prompt = parent, row["variant"]
        digest = row["prompt_sha256"]
        if not re.fullmatch("[0-9a-f]{64}",digest):
            raise ValueError("invalid prompt digest")
        definition = digest, row["duplicate_cluster"]
        if prompts.setdefault(prompt, definition) != definition:
            raise ValueError("inconsistent prompt")
        if digests.setdefault(digest, split) != split:
            raise ValueError("reused prompt across panels")
        for name in GROUPS:
            value = row.get(name)
            if value is None:
                continue
            if not isinstance(value, str) or not value.strip():
                raise ValueError("invalid group identifier")
            if assignments.setdefault((name,value), split) != split:
                raise ValueError("partition leak through "+name)
        domains[split].add(row["task_family"])
        models[split].add(row["source"])
        cell = tuple(row[k] for k in ("split","parent","variant","environment","repeat"))
        if row["source"] in panel[cell]:
            raise ValueError("duplicate design cell")
        panel[cell].add(row["source"])
    if set(models) != KNOWN | UNKNOWN:
        raise ValueError("incomplete panel set")
    if set(panel) != set(planned):
        raise ValueError("unexpected or missing planned cell")
    known = models["train"]
    if len(known) < 2 or any(models[p] != known for p in KNOWN):
        raise ValueError("inconsistent known roster")
    if (models["unknown_validation"] & models["unknown_final"] or
            any(models[p] & known for p in UNKNOWN)):
        raise ValueError("source leakage into unknown evaluation")
    if any(labels != models[cell[0]] for cell,labels in panel.items()):
        raise ValueError("unbalanced prompt exposure")
    used = set().union(*(domains[k] for k in ("train","development","calibration","unknown_validation")))
    if used & (domains["final"] | domains["environment_final"] | domains["unknown_final"]):
        raise ValueError("final task family was exposed")
    env = defaultdict(set)
    for split, _, _, environment, _ in panel:
        env[split].add(environment)
    if env["environment_final"] & set().union(*(env[k] for k in ("train","development","calibration","unknown_validation"))):
        raise ValueError("held-out environment exposed")
    return {"samples":len(seen), "partitions":len(models), "known_models":len(known)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--grid", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(audit_groups((json.loads(line) for line in sys.stdin),
                                 json.loads(args.grid.read_text(encoding="utf8")))))
