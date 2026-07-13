# dbt-insights

**Historical KPIs, performance regression detection, and alerts for dbt Core projects — no warehouse access required.**

dbt Core generates artifacts (`manifest.json`, `run_results.json`) packed with useful information about every invocation, but `run_results.json` only keeps the result of the **latest** run. `dbt-insights` captures those artifacts on every `dbt run`/`dbt build`/`dbt test`, accumulates them in a historical database, and surfaces dashboards and alerts on performance, reliability, and project health.

No warehouse credentials and no adapter-specific logic required: everything it computes comes from what dbt already knows about itself, so it works the same whether you're on Postgres, Redshift, Snowflake, BigQuery, or DuckDB.

## What it tracks

- **Performance**: execution time per model over time, compile vs. execute breakdown, regression detection against a rolling average, ranking of slowest models weighted by how many downstream models depend on them.
- **Reliability**: run and test success rates over time, "flaky" models or tests (alternating pass/fail with no apparent code changes).
- **Governance**: test and documentation coverage, orphaned models with no downstream consumers, materialization distribution (`view`/`table`/`incremental`).
- **Cost proxy**: accumulated compute time per model, folder, or tag — not a dollar figure, but the closest available signal without connecting to the warehouse, useful for prioritizing what to optimize first.

## Architecture

```
┌───────────────┐   manifest.json      ┌───────────────┐
│   dbt Core     │   run_results.json   │   collector    │
│ (your project) │ ───────────────────▶ │   (Python)     │
└───────────────┘                       └───────┬───────┘
                                                 │
                                         ┌───────▼───────┐
                                         │  PostgreSQL    │
                                         │  (history)     │
                                         └───────┬───────┘
                                                 │
                                         ┌───────▼───────┐
                                         │   Grafana      │
                                         │ dashboards +   │
                                         │ alerting       │
                                         └───────────────┘
```

The whole stack runs on Docker via `docker-compose`: the `collector` parses the artifacts and writes them to Postgres; Grafana connects natively to Postgres for dashboards and alerting (Slack, email, or webhook), with no need to build a custom notification engine.

## Repository structure

```
dbt-insights/
├── collector/
│   ├── __init__.py
│   ├── cli.py
│   ├── db.py
│   ├── parse_manifest.py
│   └── parse_run_results.py
├── docker-compose.yml
├── grafana/
│   ├── provisioning/
│   │   ├── dashboards/
│   │   │   └── dashboard.yml
│   │   └── datasources/
│   │       └── datasource.yml
│   └── dashboards/
├── sql/
│   └── schema.sql
├── examples/
│   └── dbt_project.yml
├── requirements.txt
├── README.md
└── LICENSE
```

## Quickstart

```bash
git clone https://github.com/<your-username>/dbt-insights.git
cd dbt-insights
docker compose up -d
```

Add the hook to your `dbt_project.yml` to capture every invocation automatically:

```yaml
on-run-end:
  - "{{ dbt_insights.capture() }}"
```

Or, if you'd rather not touch your dbt project, wrap the command:

```bash
dbt-insights run -- dbt build
```

Open Grafana at `http://localhost:3000` to view the dashboards.

## Data model

| Table | Content |
|---|---|
| `dbt_invocations` | Metadata for each invocation (`invocation_id`, `command`, `elapsed_time`...) |
| `dbt_nodes` | Models, tests, seeds, and snapshots in the project, from `manifest.json` |
| `dbt_node_runs` | Execution result per node and invocation, from `run_results.json` |
| `dbt_node_edges` | Dependency graph (`ref()`/`source()`) between nodes |

## Roadmap

- [ ] v0 — Basic artifact capture into Postgres
- [ ] v1 — Performance dashboards in Grafana
- [ ] v2 — Governance KPIs (test/documentation coverage, orphaned models)
- [ ] v3 — Regression detection and configurable alerts
- [ ] v4 — (future) Real cost attribution by connecting to the warehouse

## Contributing

Issues and pull requests are welcome. If you'd like to propose a new KPI, open an issue describing which `manifest.json` or `run_results.json` field would feed it.

## License

Apache License 2.0 — see [LICENSE](./LICENSE).

