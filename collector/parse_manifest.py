import json
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


def parse_manifest(manifest_path: Path) -> Tuple[List[Dict[str, object]], List[Dict[str, str]]]:
    manifest = json.loads(manifest_path.read_text())
    nodes = manifest.get('nodes', {})
    parent_map = manifest.get('parent_map', {})

    node_rows: List[Dict[str, object]] = []
    for node_id, node in nodes.items():
        node_rows.append({
            'node_id': node_id,
            'resource_type': node.get('resource_type'),
            'name': node.get('name'),
            'schema_name': node.get('schema'),
            'materialized': node.get('config', {}).get('materialized'),
            'tags': node.get('tags', []),
            'package_name': node.get('package_name'),
            'description_present': bool(node.get('metadata', {}).get('description') or node.get('description')),
            'path': node.get('original_file_path') or node.get('path'),
            'metadata': node,
        })

    edge_rows: List[Dict[str, str]] = []
    for child_node_id, parent_ids in parent_map.items():
        for parent_node_id in parent_ids:
            edge_rows.append({
                'parent_node_id': parent_node_id,
                'child_node_id': child_node_id,
            })

    return node_rows, edge_rows
