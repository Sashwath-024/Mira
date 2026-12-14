PRAGMA foreign_keys = ON;

CREATE TABLE run (
    run_id TEXT PRIMARY KEY NOT NULL,
    dataset_version TEXT NOT NULL,
    git_revision TEXT NOT NULL,
    config_sha256 TEXT NOT NULL CHECK(length(config_sha256)=64),
    catalogue_sha256 TEXT NOT NULL CHECK(length(catalogue_sha256)=64),
    created_utc TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('synthetic','smoke','study'))
) STRICT;

CREATE TABLE template (
    template_id TEXT PRIMARY KEY NOT NULL,
    family TEXT NOT NULL,
    split TEXT NOT NULL CHECK(split IN ('smoke','train','validation','test'))
) STRICT;

CREATE TABLE parent (
    parent_id TEXT PRIMARY KEY NOT NULL,
    template_id TEXT NOT NULL REFERENCES template
) STRICT;

CREATE TABLE prompt (
    prompt_id TEXT PRIMARY KEY NOT NULL,
    parent_id TEXT NOT NULL REFERENCES parent,
    intervention TEXT NOT NULL,
    body TEXT NOT NULL UNIQUE,
    expected TEXT,
    UNIQUE(parent_id, intervention)
) STRICT;

CREATE TABLE source (
    source_id TEXT PRIMARY KEY NOT NULL,
    model_family TEXT NOT NULL,
    model_id TEXT NOT NULL,
    revision TEXT NOT NULL CHECK(length(trim(revision))>0),
    effort TEXT,
    provider TEXT NOT NULL,
    provenance TEXT NOT NULL,
    terms_evidence TEXT NOT NULL,
    approval TEXT NOT NULL CHECK(approval IN ('synthetic','hold','research')),
    redistribution INTEGER NOT NULL DEFAULT 0 CHECK(redistribution IN (0,1))
) STRICT;

CREATE TABLE response (
    sample_id TEXT PRIMARY KEY NOT NULL,
    run_id TEXT NOT NULL REFERENCES run,
    prompt_id TEXT NOT NULL REFERENCES prompt,
    source_id TEXT NOT NULL REFERENCES source,
    environment TEXT NOT NULL,
    repetition INTEGER NOT NULL CHECK(repetition>=1),
    session_id TEXT NOT NULL UNIQUE,
    collected_utc TEXT NOT NULL,
    settings_json TEXT NOT NULL CHECK(json_valid(settings_json)),
    raw_response TEXT NOT NULL,
    response_type TEXT NOT NULL,
    correctness INTEGER CHECK(correctness IN (0,1)),
    error_category TEXT,
    input_tokens INTEGER CHECK(input_tokens>=0),
    output_tokens INTEGER CHECK(output_tokens>=0),
    latency_ms INTEGER CHECK(latency_ms>=0),
    cost_microusd INTEGER NOT NULL CHECK(cost_microusd=0),
    UNIQUE(run_id,prompt_id,source_id,environment,repetition)
) STRICT;

CREATE TRIGGER check_source BEFORE INSERT ON response
BEGIN
    SELECT CASE WHEN NOT EXISTS (
        SELECT 1 FROM run r, source s, prompt p
        JOIN parent USING(parent_id) JOIN template USING(template_id)
        WHERE r.run_id=NEW.run_id AND s.source_id=NEW.source_id
          AND p.prompt_id=NEW.prompt_id AND (
            (r.kind='synthetic' AND s.approval='synthetic') OR
            (s.approval='research' AND (
                (r.kind='smoke' AND split='smoke') OR
                (r.kind='study' AND split<>'smoke')
            ))
          )
    ) THEN RAISE(ABORT, 'incompatible source, run or partition') END;
END;

-- Feature projection for passive experiments. Labels must be joined separately.
CREATE VIEW passive_text AS
SELECT raw_response FROM response JOIN run USING(run_id)
JOIN source USING(source_id) JOIN prompt USING(prompt_id)
JOIN parent USING(parent_id) JOIN template USING(template_id)
WHERE kind='study' AND approval='research' AND split='train';
