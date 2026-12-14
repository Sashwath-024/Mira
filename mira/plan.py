"""Validate the frozen snapshot and generate a reproducible offline allocation."""
import csv
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def load_inputs():
    config = json.loads((ROOT / "configs/pilot.json").read_text(encoding="utf8"))
    path = ROOT / "catalogue" / config["snapshot"]
    with path.open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return config, rows, fingerprint(path.read_bytes())


def validate(config, rows):
    if config["authorized_usd"] != 0:
        raise ValueError("Offline plan has no spending authority")
    if len(rows) != config["expected_rows"]:
        raise ValueError("Snapshot size changed")
    labels = set()
    for rank, row in enumerate(rows, 1):
        if None in row or None in row.values() or int(row["rank"]) != rank:
            raise ValueError(f"Malformed record at {rank}")
        label = row["arena_label"]
        if not label.strip() or label in labels or not row["organization"]:
            raise ValueError(f"Missing or duplicate identity at {rank}")
        labels.add(label)
        if (row["terms"], row["ground_truth"], row["support"],
                row["arena_equivalence"]) != ("hold", "unverified", "none", "unverified"):
            raise ValueError("Frozen discovery snapshot cannot authorize sampling")
        for name in ("router_usd_in_M", "router_usd_out_M"):
            if bool(row["router_candidate"]) != bool(row[name]):
                raise ValueError(f"Incomplete route at {rank}")
            if row[name]:
                rate = Decimal(row[name])
                if not rate.is_finite() or rate < 0:
                    raise ValueError("Invalid price")
    ranks = config["cost_scenario_ranks"]
    if not ranks or len(set(ranks)) != len(ranks) or any(
            not 1 <= i <= len(rows) or not rows[i-1]["router_candidate"] for i in ranks):
        raise ValueError("Invalid cost scenario")


def allocation(config):
    """Reserve template slots before task authoring, independent of model identity."""
    slots = [s for s, count in config["templates_by_split"].items() for _ in range(count)]
    for family in config["families"]:
        names = [f"{family}-{i}" for i in range(len(slots))]
        names.sort(key=lambda t: fingerprint(f"{config['seed']}/{t}".encode()))
        for name, split in zip(names, slots, strict=True):
            for i in range(config["instances_per_template"]):
                yield {"template": name, "parent": f"{name}/{i}", "split": split}


def estimate(config, rows, calls, output_tokens):
    total = Decimal(0)
    for rank in config["cost_scenario_ranks"]:
        row = rows[rank-1]
        total += calls * (config["input_tokens"] * Decimal(row["router_usd_in_M"])
                          + output_tokens * Decimal(row["router_usd_out_M"]))
    return total / 1_000_000


def summary():
    config, rows, digest = load_inputs()
    validate(config, rows)
    plan = list(allocation(config))
    calls = len(plan) * len(config["variants"]) * config["repetitions"] * len(config["environments"])
    return {
        "catalogue_sha256": digest,
        "plan_sha256": fingerprint(json.dumps([config, plan], sort_keys=True).encode()),
        "configurations": len(rows),
        "organizations": len({r["organization"] for r in rows}),
        "model_labels": len({r["model_version_label"] for r in rows}),
        "nonempty": {k: sum(bool(r[k]) for r in rows) for k in
                     ("effort", "official_api_candidate", "router_candidate", "free_lead", "weight_lead")},
        "parent_slots": dict(Counter(p["split"] for p in plan)),
        "planned_outputs": calls * len(config["cost_scenario_ranks"]),
        "scenario_usd": {str(n): str(estimate(config, rows, calls, n))
                         for n in (config["output_tokens"], config["stress_output_tokens"])},
        "authorized_usd": config["authorized_usd"]
    }


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
