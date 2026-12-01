"""Generate the SQL to import documented Xepa profiler benchmarks without raw frames."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROOM = "nmSKpn8"
NAME = "Xepa - Piloto Data Center v4"
TRAVERSAL = "docs/resultados/travessia-racks-2026-11-29.json"
PROFILE = "docs/PERFIL-RACKS-DATA-CENTER-2026-11-27.md"


def record(key, date, build, protocol, condition, metrics, source, frames=None):
    return {
        "key": hashlib.sha256(key.encode()).hexdigest()[:36],
        "date": date,
        "data": {
            "kind": "documented_summary",
            "startedAt": date,
            "build": build,
            "protocol": protocol,
            "condition": condition,
            "device": "GTX 650",
            "buffer": [1472, 769],
            "sourceDocument": source,
            "metrics": metrics,
            "frames": frames,
        },
    }


def fixed_camera():
    build = "hub-27cb52967d09ebe4e8b5"
    for index, (condition, frame, cpu, gpu) in enumerate([
        ("Tudo visível", 33.4, 19.1, 44.4),
        ("Malhas do pacote ocultas", 16.8, 21.4, 44.5),
        ("Telas R02 ocultas", 16.8, 18.8, 16.2),
        ("Pulsos ocultos", 33.4, 23.4, 44.7),
    ]):
        yield record(f"fixed-view-{index}", "2026-11-27", build, "Câmera fixa · visibilidade",
                     condition, {"frameMs": {"p95": frame}, "renderCpuMs": {"p95": cpu}, "gpuMs": {"p95": gpu}}, PROFILE)
    for cadence, frame, cpu, gpu in [(5, 50.1, 33.3, 74.2), (1, 33.4, 27.2, 17.7)]:
        yield record(f"upload-rate-{cadence}", "2026-11-27", None,
                     "Câmera fixa · cadência dos monitores", f"Atualização a {cadence} Hz",
                     {"frameMs": {"p95": frame}, "renderCpuMs": {"p95": cpu}, "gpuMs": {"p95": gpu}}, PROFILE)


def traversal():
    data = json.loads((ROOT / TRAVERSAL).read_text(encoding="utf-8-sig"))
    assert data["room"].split("/")[3] == ROOM
    for run in data["runs"]:
        build = run["bundle"].rsplit("/", 1)[-1].removesuffix(".js")
        trial, pace = run["label"].split("-", 1)
        for segment, label in [("approach", "Aproximação"), ("threshold", "Soleira"), ("interior", "Interior")]:
            measured = run[segment]
            yield record(f"traversal-{run['label']}-{segment}", "2026-11-29", build,
                         f"Travessia · {label} · {pace}", f"Passagem {trial}",
                         {"frameMs": {"p95": measured["p95"], "p99": measured["p99"]},
                          "fps": {"mean": measured["fps"]}}, TRAVERSAL, measured["frames"])


def sql_literal(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    entries = list(fixed_camera()) + list(traversal())
    payload = sql_literal(json.dumps(entries, ensure_ascii=True))
    room_path = sql_literal("/" + ROOM)
    name = sql_literal(NAME + " - Historico documentado")
    print(f"""
BEGIN;
SELECT pg_advisory_xact_lock(20261129190000);
DO $check$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM ret0.hubs WHERE hub_sid = {sql_literal(ROOM)}) THEN
    RAISE EXCEPTION 'A sala piloto nao existe neste banco';
  END IF;
END
$check$;
INSERT INTO ret0.xepa_profiler_experiments (name, room_path, created_at)
SELECT {name}, {room_path}, TIMESTAMP '2026-11-27'
WHERE NOT EXISTS (
  SELECT 1 FROM ret0.xepa_profiler_experiments WHERE name = {name} AND room_path = {room_path}
);
INSERT INTO ret0.xepa_profiler_captures (experiment_id, capture_key, metadata, payload, created_at)
SELECT e.id, r->>'key', r->'data', r->'data', (r->>'date')::date
FROM jsonb_array_elements({payload}::jsonb) AS r
CROSS JOIN LATERAL (
  SELECT id FROM ret0.xepa_profiler_experiments
  WHERE name = {name} AND room_path = {room_path} ORDER BY id LIMIT 1
) AS e
ON CONFLICT (experiment_id, capture_key) DO UPDATE
SET metadata = EXCLUDED.metadata, payload = EXCLUDED.payload, created_at = EXCLUDED.created_at
WHERE (xepa_profiler_captures.metadata, xepa_profiler_captures.payload, xepa_profiler_captures.created_at)
  IS DISTINCT FROM (EXCLUDED.metadata, EXCLUDED.payload, EXCLUDED.created_at);
COMMIT;
""")


if __name__ == "__main__":
    main()
