"""Read-only Cluster-21 preflight. No job submission or historical count inputs."""
from dataclasses import asdict
from hashlib import sha256
import json
from math import log, sqrt
from uuid import UUID

from src.cluster_confirm import ROOT, RUNS, SHOTS, read
from src.cluster_scale_pilot import layouts, prepare
from src.cluster_scale_series import REPLACEMENT
from src.emerald_metrics import job_metadata, review_job

SNAPSHOT = UUID("c4624b70-b1e9-4087-b01e-8aee0dd59b8e")
PREP = "0ba92cfc5f9b54d1f67c0e2311b64f217d6ec00e92d188a93b7acaba01991629"
NATIVE = ["b2172c6829135caaaf7357c65c7f4394bdd48baa04f634f52bdd2bc3a88993c6",
          "9e55a3e00043084a1eec0017c426a225f7dafc69d5c314d2b3e122329b9a0c8e"]
SERIES = ROOT / "results/raw/cluster_confirmation/emerald21_v2_c4624b70"
MANIFEST = ROOT / "results/processed/emerald21_v2_c4624b70.json"


def current(backend):
    arch = backend.client.get_dynamic_quantum_architecture(None)
    if backend.name != "emerald" or arch.calibration_set_id != SNAPSHOT:
        raise ValueError("Current Emerald calibration changed")
    return arch


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def preflight(backend):
    if SERIES.exists():
        raise FileExistsError("Fresh directory already exists. Inspect for prior dispatch.")
    arch = current(backend)
    path = layouts()[1]
    ref = read(REPLACEMENT/"plan.json")
    edges = {frozenset(edge) for edge in arch.gates["cz"].loci}
    if any(frozenset(edge) not in edges for edge in zip(path, path[1:])):
        raise ValueError("Missing native CZ edge")
    if ((RUNS, SHOTS) != (10, 4096) or
            (backend.max_circuits is not None and backend.max_circuits < 2)):
        raise ValueError("Batch size or protocol mismatch")
    pair, part = prepare(backend, path, parallel=True)
    if (len(pair) != 2 or part["preparation_sha256"] != PREP
            or any(part[k] != ref[k] for k in ("layout", "settings", "cz_order"))
            or any(m["depth"] != 5 or m["swap_operations"] for m in part["settings"])):
        raise ValueError("Changed preparation, mapping or circuit metrics")
    definition = backend.create_circuit_job_definition(pair, shots=SHOTS)
    native = json.loads(json.dumps([asdict(c) for c in definition.circuits]))
    meta = job_metadata(definition, [path])
    if (str(definition.calibration_set_id) != str(SNAPSHOT)
            or review_job(meta, expected_calibration=SNAPSHOT)
            or [digest(c) for c in native] != NATIVE):
        raise ValueError("Changed calibration, native operations or measurement wiring")
    # Compare against the earlier design only after exact v2 hashes pass.
    prior = read(REPLACEMENT/"submitted_circuits.json")
    for new, old in zip(native, prior, strict=True):
        for op, ref_op in zip(new["instructions"], old["instructions"], strict=True):
            if op["name"] == ref_op["name"] == "prx":
                if abs(op["args"]["angle"] - ref_op["args"]["angle"]) <= 2**-52:
                    ref_op["args"]["angle"] = op["args"]["angle"]
    if native != prior:
        raise ValueError("Unexpected change from archived design")
    current(backend)
    return dict(series=str(SERIES.relative_to(ROOT)), backend="emerald", snapshot=str(SNAPSHOT),
                **part, circuits=[c.name for c in pair], native_sha256=[digest(c) for c in native],
                metadata=meta, runs=RUNS, shots_per_circuit=SHOTS, total_shots=2*RUNS*SHOTS,
                primary="half_credit", secondary="two_color", rule=ref["rule"],
                penalty95=sqrt(log(20)/(SHOTS*RUNS)), historical_runs_included=0,
                readout_mitigation=False, postselection=False)
