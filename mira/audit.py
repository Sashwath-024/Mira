"""Read-only acceptance checks for the fixed local pilot. Never print raw responses."""
import hashlib
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from difflib import SequenceMatcher

from mira.smoke import (CATALOGUE, CONFIG, DB, PLAN, RUN, SOURCES, artifact,
                        grid, prompts, seed_for, sha)


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def require(condition, why):
    if not condition:
        raise ValueError(why)


def load(db):
    require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)], "SQLite integrity")
    require(not db.execute("PRAGMA foreign_key_check").fetchall(), "broken reference")
    runs = db.execute("SELECT run_id,dataset_version,config_sha256,catalogue_sha256,kind FROM run").fetchall()
    require(runs == [(RUN, RUN, sha(CONFIG), sha(CATALOGUE), "smoke")], "manifest mismatch")
    sources = db.execute("SELECT * FROM source ORDER BY source_id").fetchall()
    expected = [(s["key"], s["family"], s["model_id"], s["revision"], None, "local",
                 s["sha256"]["model.safetensors"], "research/access.md", "research", 0)
                for s in SOURCES]
    require(sources == sorted(expected), "unrecognized provenance or terms")
    actual = db.execute("""SELECT prompt_id, family, parent_id, intervention, body, expected,
        template_id, split FROM prompt JOIN parent USING(parent_id) JOIN template USING(template_id)""")
    require(set(actual) == {(i, f, p, v, body, json.dumps(e), p, "smoke")
                            for i, f, p, v, body, e in prompts()}, "prompt or split drift")
    result = {}
    runtime = set()
    sessions = set()
    seeds = set()
    cursor = db.execute("SELECT * FROM response ORDER BY source_id,prompt_id,repetition")
    for row in cursor:
        item = dict(zip([d[0] for d in cursor.description], row, strict=True))
        identity = tuple(item[k] for k in ("source_id", "prompt_id", "repetition"))
        require(identity not in result and item["session_id"] not in sessions, "duplicate")
        require(item["environment"] == "E0" and item["run_id"] == RUN and
                item["cost_microusd"] == 0 and item["response_type"] == "text", "run drift")
        settings = json.loads(item["settings_json"])
        seed = settings.pop("seed")
        require(seed == seed_for(*identity) and seed not in seeds, "seed mismatch")
        for name, value in dict(PLAN["settings"], attention="eager", device="cpu",
                                dtype="float32", threads=PLAN["threads"]).items():
            require(settings.pop(name) == value, "generation drift")
        require(set(settings) == {"python", "torch", "transformers"}, "runtime")
        runtime.add(json.dumps(settings, sort_keys=True))
        require(datetime.fromisoformat(item["collected_utc"]).tzinfo is not None, "timestamp")
        issue = item["error_category"]
        require(issue in (None, "length", "empty") and
                (issue == "empty") == (not item["raw_response"].strip()), "termination")
        require(0 < item["output_tokens"] <= PLAN["settings"]["max_new_tokens"] and
                item["input_tokens"] > 0 and item["latency_ms"] >= 0, "token or time count")
        require(issue != "length" or item["output_tokens"] == PLAN["settings"]["max_new_tokens"],
                "premature termination")
        sessions.add(item["session_id"])
        seeds.add(seed)
        result[identity] = item
    require(set(result) == grid(), "missing or unexpected cells")
    require(len(runtime) == 1, "mixed runtimes")
    return result


def check_answer(raw, expected):
    """Conservative format checks. Not a judge of semantic correctness."""
    if isinstance(expected, list):
        try:
            actual = json.loads(raw)
            return actual == expected and all(type(a) is type(b) for a, b in zip(actual, expected))
        except (ValueError, RecursionError):
            return False
    if isinstance(expected, int):
        numbers = re.findall(r"-?\d+(?:\.\d+)?", raw)
        return bool(numbers) and numbers[-1] == str(expected)
    if expected is not None:
        return bool(re.search(r"\b" + re.escape(expected) + r"\b", raw, flags=re.I))
    return None


def report(rows):
    failed = {p.split("-")[0] for (_, p, _), r in rows.items() if r["error_category"]}
    normal = defaultdict(set)
    answers = {p[0]: p[-1] for p in prompts()}
    summary = {}
    for source in SOURCES:
        key = source["key"]
        selected = [r for (s, _, _), r in rows.items() if s == key]
        checks = []
        for r in selected:
            normal[normalize(r["raw_response"])].add(key)
            check = check_answer(r["raw_response"], answers[r["prompt_id"]])
            if check is not None:
                checks.append(check)
        summary[key] = dict(count=len(selected), terminations=dict(Counter(
            r["error_category"] or "eos" for r in selected)), checks_passed=sum(checks),
            checks_applied=len(checks), **{k: sum(r[k] for r in selected)
                                          for k in ("input_tokens", "output_tokens", "latency_ms")})
    bodies = list(prompts())
    near = sum(a[2] != b[2] and SequenceMatcher(None, normalize(a[4]), normalize(b[4])).ratio() >= .85
               for i, a in enumerate(bodies) for b in bodies[:i])
    digest = hashlib.sha256(json.dumps(list(rows.values()), sort_keys=True).encode()).hexdigest()
    stable = [[key, rows[key]["raw_response"], rows[key]["error_category"],
               rows[key]["input_tokens"], rows[key]["output_tokens"],
               json.loads(rows[key]["settings_json"])] for key in sorted(rows)]
    content = hashlib.sha256(json.dumps([sha(CONFIG), sha(CATALOGUE), stable], sort_keys=True).encode())
    return dict(dataset_sha256=digest, content_sha256=content.hexdigest(), rows=len(rows), by_source=summary,
                cross_parent_prompt_similarity_flags=near,
                redundant_normalized_answers=len(rows)-len(normal),
                shared_normalized_strings=sum(len(x) > 1 for x in normal.values()),
                usable_blocks=len(PLAN["parents"])-len(failed), total_blocks=len(PLAN["parents"]),
                completion_gate="fail" if failed else "pass")


def audited():
    for source in SOURCES:
        artifact(source)
    db = sqlite3.connect(DB.as_uri() + "?mode=ro", uri=True)
    try:
        return load(db)
    finally:
        db.close()


if __name__ == "__main__":
    print(json.dumps(report(audited()), indent=2))
