import json
from pathlib import Path
from typing import Any, Dict, Iterable, List


def _phase_duration(timing: Iterable[Dict[str, Any]], phase_name: str) -> float:
    return sum(item.get('duration', 0.0) for item in timing if phase_name in item.get('name', '').lower())


def parse_run_results(run_results_path: Path) -> Dict[str, Any]:
    payload = json.loads(run_results_path.read_text())
    metadata = payload.get('metadata', {})
    invocation = {
        'invocation_id': metadata.get('invocation_id'),
        'generated_at': metadata.get('generated_at'),
        'dbt_version': metadata.get('dbt_version'),
        'command': metadata.get('env', {}).get('args', {}).get('which'),
        'target_name': metadata.get('target_name'),
        'elapsed_time': payload.get('elapsed_time'),
        'metadata': metadata,
    }

    node_runs: List[Dict[str, Any]] = []
    for result in payload.get('results', []):
        timing = result.get('timing') or []
        node_runs.append({
            'invocation_id': invocation['invocation_id'],
            'node_id': result.get('unique_id'),
            'status': result.get('status'),
            'execution_time': result.get('execution_time'),
            'compile_time': _phase_duration(timing, 'compile'),
            'execute_time': _phase_duration(timing, 'execute'),
            'thread_id': result.get('thread_id'),
            'adapter_response': result.get('adapter_response'),
        })

    return {'invocation': invocation, 'node_runs': node_runs}
