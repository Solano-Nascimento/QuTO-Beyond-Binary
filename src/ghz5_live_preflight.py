"""Read-only Spark preflight. Build a definition locally, never submit it."""
from dataclasses import asdict
from hashlib import sha256
import json
from math import log, sqrt, pi, isclose, remainder
from random import Random

from .ghz5_tomography import ROOT, LAYOUT, circuits, analyze
from .ghz_lagrange import backend_topology, lagrange_star_layout
from .ghz_witness import estimate_witness, hoeffding_fidelity_lower_bound

LOCK = "78ca3e2f-e0df-4052-97f9-9072f9c10c58"
OUTPUT = ROOT / "results/processed/ghz/ghz5_lagrange_tomography_manifest.json"
ORIGINAL = OUTPUT
OUTPUT = ORIGINAL.with_name("ghz5_lagrange_tomography_512_manifest.json")
SHOTS = 512
PENALTY = sqrt(log(20)*5/(32*SHOTS))


def digest(obj):
    return sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def require(ok, label):
    if not ok:
        raise ValueError(f"Stop tomography: {label}")


def check_default(backend):
    """Call before dispatch, on each job status poll and after completion."""
    require(str(backend.client.get_dynamic_quantum_architecture(None).calibration_set_id)
            == LOCK, "default calibration changed")


def prepare(backend):
    check_default(backend)
    topology = backend_topology(backend)
    require(topology["index_to_name"] == [f"QB{i}" for i in range(1,6)]
            and tuple(lagrange_star_layout(backend)) == LAYOUT, "layout")
    require(backend.max_circuits is None or backend.max_circuits >= 243, "batch limit")
    archive = ROOT / "results/processed/ghz/lagrange_pilot_hash_audit/retrieved_job_circuits.json"
    ops = json.loads(archive.read_text())["jobs"][0]["circuits"][0]["instructions"]
    plan = circuits()
    order = sorted(plan)
    Random(513).shuffle(order)
    job = backend.create_circuit_job_definition([plan[s] for s in order], shots=SHOTS)
    require(str(job.calibration_set_id) == LOCK and job.shots == SHOTS
            and not job.qubit_mapping and len(job.circuits) == len(order) == 243, "job definition")
    rows = []
    mapping = [f"QB{i+1}" for i in LAYOUT]
    for s, circuit in zip(order, job.circuits):
        native = asdict(circuit)
        seq = native["instructions"]
        require(native["name"] == "T_"+s and digest(seq[:13]) == digest(ops[:-5])
                and digest(seq[-5:]) == digest(ops[-5:]), "prefix or measurement wiring")
        axes = [(j, a) for j,a in enumerate(s) if a != "Z"]
        require(len(seq) == 18 + len(axes), "unexpected gates")
        for (j,a), gate in zip(axes, seq[13:-5]):
            phase = (-pi/2 if a == "X" else 0) + (pi if j == 0 else 0)
            require(gate["name"] == "prx" and list(gate["locus"]) == [mapping[j]]
                    and isclose(gate["args"]["angle"], pi/2)
                    and abs(remainder(gate["args"]["phase"]-phase, 2*pi)) < 1e-10,
                    "analyser axis")
        rows.append(dict(setting=s, depth=plan[s].depth(), sha256=digest(native)))
    check_default(backend)
    manifest = dict(status="HOLD pending budget and queue verification",
                    backend=topology["backend"], calibration_set_id=LOCK,
                    policy="https://pages.linksfoundation.com/links-iqm-spark/docs/01-Usage/#machine-load-policies",
                    concurrent_shots_cap=2500000, sdk_max_circuits=backend.max_circuits,
                    jobs=1, shots_per_circuit=SHOTS, total_shots=243*SHOTS,
                    execution_seconds_estimate=[51,53], cz_per_circuit=4,
                    logical_to_physical=mapping, classical_bits=list(range(5)),
                    setting_order="q0..q4", histogram_order="c4..c0",
                    prefix_sha256=digest(ops[:-5]), measurements_sha256=digest(ops[-5:]),
                    digest_format="SHA256 compact sorted JSON of IQM dataclass fields",
                    shuffle_seed=513, batch=rows,
                    guard="Check default before, during and after. Require returned calibration ID. Quarantine on mismatch or missing provenance.",
                    primary="Linear GHZ+ fidelity, direct one-sided Hoeffding 95% lower > 0.5",
                    penalty=PENALTY, secondary="PSD projection descriptive only. Same-job ZZZZZ/XXXXX witness with historical union bound. No mitigation or post-selection.")
    require(rows == json.loads(ORIGINAL.read_text())["batch"], "original batch drift")
    if OUTPUT.exists():
        require(json.loads(OUTPUT.read_text()) == manifest, "frozen manifest changed")
    return job, manifest


def compare(counts, returned_calibration):
    require(str(returned_calibration) == LOCK, "returned calibration")
    result = analyze(counts, SHOTS)
    witness = estimate_witness(counts["ZZZZZ"], counts["XXXXX"], 5)
    lower = result["linear_F"] - PENALTY
    return dict(**result, lower95=lower, certified=lower > .5,
                witness_lower95=hoeffding_fidelity_lower_bound(witness),
                difference=result["linear_F"] - result["witness"])
