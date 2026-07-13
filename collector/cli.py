import argparse
from pathlib import Path

from db import Database
from parse_manifest import parse_manifest
from parse_run_results import parse_run_results


def main() -> None:
    parser = argparse.ArgumentParser(description='dbt-insights collector CLI')
    parser.add_argument('--target', default='target', help='dbt target directory')
    parser.add_argument('--database-url', default='postgresql://dbt_insights:dbt_insights@localhost:5432/dbt_insights', help='Database URL')
    args = parser.parse_args()

    target_dir = Path(args.target)
    manifest_path = target_dir / 'manifest.json'
    run_results_path = target_dir / 'run_results.json'

    db = Database(args.database_url)
    db.create_schema()

    manifest_rows, edges = parse_manifest(manifest_path)
    run_rows = parse_run_results(run_results_path)

    db.upsert_nodes(manifest_rows)
    db.upsert_edges(edges)
    db.insert_invocation(run_rows['invocation'])
    db.insert_node_runs(run_rows['node_runs'])


if __name__ == '__main__':
    main()
