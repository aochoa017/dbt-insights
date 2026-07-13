import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

import psycopg2
from psycopg2.extras import execute_values


class Database:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def _connect(self):
        return psycopg2.connect(self.database_url)

    def create_schema(self) -> None:
        with self._connect() as conn:
            with conn.cursor() as cur:
                schema_sql = Path(__file__).resolve().parents[1] / 'sql' / 'schema.sql'
                cur.execute(schema_sql.read_text())
                conn.commit()

    def upsert_nodes(self, nodes: Iterable[Dict[str, Any]]) -> None:
        query = '''
        INSERT INTO dbt_nodes (node_id, resource_type, name, schema_name, materialized, tags, package_name, description_present, path, metadata)
        VALUES %s
        ON CONFLICT (node_id) DO UPDATE SET
          resource_type = EXCLUDED.resource_type,
          name = EXCLUDED.name,
          schema_name = EXCLUDED.schema_name,
          materialized = EXCLUDED.materialized,
          tags = EXCLUDED.tags,
          package_name = EXCLUDED.package_name,
          description_present = EXCLUDED.description_present,
          path = EXCLUDED.path,
          metadata = EXCLUDED.metadata,
          updated_at = now();
        '''
        values = [(
            node['node_id'],
            node['resource_type'],
            node['name'],
            node['schema_name'],
            node['materialized'],
            node['tags'],
            node['package_name'],
            node['description_present'],
            node['path'],
            json.dumps(node['metadata']),
        ) for node in nodes]

        with self._connect() as conn:
            with conn.cursor() as cur:
                execute_values(cur, query, values)
                conn.commit()

    def upsert_edges(self, edges: Iterable[Dict[str, str]]) -> None:
        query = '''
        INSERT INTO dbt_node_edges (parent_node_id, child_node_id)
        VALUES %s
        ON CONFLICT DO NOTHING;
        '''
        values = [(edge['parent_node_id'], edge['child_node_id']) for edge in edges]

        with self._connect() as conn:
            with conn.cursor() as cur:
                execute_values(cur, query, values)
                conn.commit()

    def insert_invocation(self, invocation: Dict[str, Any]) -> None:
        query = '''
        INSERT INTO dbt_invocations (invocation_id, generated_at, dbt_version, command, target_name, elapsed_time, metadata)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (invocation_id) DO NOTHING;
        '''
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (
                    invocation['invocation_id'],
                    invocation['generated_at'],
                    invocation['dbt_version'],
                    invocation['command'],
                    invocation['target_name'],
                    invocation['elapsed_time'],
                    json.dumps(invocation['metadata']),
                ))
                conn.commit()

    def insert_node_runs(self, node_runs: Iterable[Dict[str, Any]]) -> None:
        query = '''
        INSERT INTO dbt_node_runs (invocation_id, node_id, status, execution_time, compile_time, execute_time, thread_id, adapter_response)
        VALUES %s
        ON CONFLICT (invocation_id, node_id) DO NOTHING;
        '''
        values = [(
            run['invocation_id'],
            run['node_id'],
            run['status'],
            run['execution_time'],
            run['compile_time'],
            run['execute_time'],
            run['thread_id'],
            json.dumps(run['adapter_response']),
        ) for run in node_runs]

        with self._connect() as conn:
            with conn.cursor() as cur:
                execute_values(cur, query, values)
                conn.commit()
