"""Record what the run read, wrote and checked, as an OpenLineage run event (JSON), so anyone can audit a number later."""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import UTC, datetime
from pathlib import Path

PRODUCER = "https://paddymaddy.com/pipelines/time-entries"
SCHEMA_URL = "https://openlineage.io/spec/2-0-2/OpenLineage.json#/definitions/RunEvent"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_event(source: Path, results: list, outputs: dict[str, int], schema: dict[str, str], when: datetime | None = None) -> dict:
    return {
        "eventType": "COMPLETE",
        "eventTime": (when or datetime.now(UTC)).isoformat(),
        "producer": PRODUCER,
        "schemaURL": SCHEMA_URL,
        "run": {"runId": str(uuid.uuid4())},
        "job": {"namespace": "paddymaddy-data", "name": "time_entries_daily"},
        "inputs": [{
            "namespace": "file", "name": source.name,
            "facets": {
                "schema": {"fields": [{"name": k, "type": v} for k, v in schema.items()]},
                "dataQualityAssertions": {"assertions": [
                    {"assertion": r.expectation, "success": r.success, **({"column": r.column} if r.column else {})} for r in results]},
            },
            "inputFacets": {"sha256": file_sha256(source)},
        }],
        "outputs": [{"namespace": "postgres://billing", "name": name, "facets": {"rowCount": n}} for name, n in outputs.items()],
    }


def write(event: dict, folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / f"{event['job']['name']}_{event['run']['runId']}.json"
    p.write_text(json.dumps(event, indent=2), encoding="utf-8")
    return p
