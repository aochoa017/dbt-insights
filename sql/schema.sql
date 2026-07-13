-- dbt-insights schema for historical artifact capture

CREATE TABLE IF NOT EXISTS dbt_invocations (
    invocation_id TEXT PRIMARY KEY,
    generated_at TIMESTAMPTZ NOT NULL,
    dbt_version TEXT,
    command TEXT,
    target_name TEXT,
    elapsed_time DOUBLE PRECISION,
    metadata JSONB
);

CREATE TABLE IF NOT EXISTS dbt_nodes (
    node_id TEXT PRIMARY KEY,
    resource_type TEXT,
    name TEXT,
    schema_name TEXT,
    materialized TEXT,
    tags TEXT[],
    package_name TEXT,
    description_present BOOLEAN,
    path TEXT,
    metadata JSONB,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS dbt_node_runs (
    invocation_id TEXT NOT NULL REFERENCES dbt_invocations(invocation_id),
    node_id TEXT NOT NULL REFERENCES dbt_nodes(node_id),
    status TEXT,
    execution_time DOUBLE PRECISION,
    compile_time DOUBLE PRECISION,
    execute_time DOUBLE PRECISION,
    thread_id INTEGER,
    adapter_response JSONB,
    PRIMARY KEY (invocation_id, node_id)
);

CREATE TABLE IF NOT EXISTS dbt_node_edges (
    parent_node_id TEXT NOT NULL REFERENCES dbt_nodes(node_id),
    child_node_id TEXT NOT NULL REFERENCES dbt_nodes(node_id),
    PRIMARY KEY (parent_node_id, child_node_id)
);
