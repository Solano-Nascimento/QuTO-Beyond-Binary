"""Offline Emerald 22-qubit readout-reference pilot.

This module prepares a dry-run only. It never connects to a provider or submits jobs.
"""

from __future__ import annotations

import json
import argparse
from getpass import getpass
from datetime import datetime, timezone
from uuid import uuid4
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit import transpile
from qiskit_aer import AerSimulator

from src.cluster import create_linear_cluster
from src.cluster_emerald import profile
from src.cluster_two import estimate, measurements

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "calibration_data" / "calibration-data-2026-12-12T05_15_42.060875Z.json"
CLUSTER22_LAYOUT = (
    "QB24", "QB25", "QB17", "QB9", "QB3", "QB4", "QB10", "QB18",
    "QB26", "QB34", "QB42", "QB48", "QB49", "QB43", "QB44", "QB50",
    "QB51", "QB45", "QB37", "QB29", "QB30", "QB22",
)


def reference_patterns(n: int = 22) -> tuple[dict[str, str], ...]:
    if type(n) is not int or n < 2:
        raise ValueError("Reference patterns require at least two qubits")
    patterns = [
        ("0000_fit", "0" * n),
        ("1111_fit", "1" * n),
        ("0101_validate", "01" * (n // 2) + ("0" if n % 2 else "")),
        ("1010_validate", "10" * (n // 2) + ("1" if n % 2 else "")),
        ("0011_validate", ("0011" * ((n + 3) // 4))[:n]),
        ("1100_validate", ("1100" * ((n + 3) // 4))[:n]),
    ]
    return tuple(dict(name=name, logical_bits=bits, role="fit" if "fit" in name else "held_out")
                 for name, bits in patterns)


def reference_circuits(n: int = 22) -> list[QuantumCircuit]:
    circuits = []
    for pattern in reference_patterns(n):
        circuit = QuantumCircuit(n, n, name=pattern["name"])
        for logical, bit in enumerate(pattern["logical_bits"]):
            if bit == "1":
                circuit.x(logical)
        circuit.barrier()
        circuit.measure(range(n), range(n))
        circuit.metadata = {"reference_role": pattern["role"],
                            "logical_bits": pattern["logical_bits"]}
        circuits.append(circuit)
    return circuits


def plan(snapshot: Path = SNAPSHOT) -> dict:
    calibration, nodes, edges = profile(snapshot)
    from src.cluster_emerald import choose
    scaled_nodes = {q: (a, b, err * 0.5) for q, (a, b, err) in nodes.items()}
    layout = choose(scaled_nodes, {pair: err * 0.5 for pair, err in edges.items()},
                    22, width=2048)
    patterns = reference_patterns(22)
    witness = measurements(create_linear_cluster(22, parallel=True))
    witness_pairs = [
        {"name": circuit.name, "logical_qubits": list(range(22))}
        for circuit in witness
    ]
    return {
        "backend": "emerald",
        "calibration_set_id": calibration,
        "target": 22,
        "layout_logical_order": list(layout),
        "parallel_cz": True,
        "preparation": "linear cluster",
        "native_cz_per_witness_setting": 21,
        "patterns": list(patterns),
        "time_blocks": 2,
        "shots_per_pattern_per_block": 2048,
        "reference_shots": 6 * 2 * 2048,
        "witness_shots_per_setting": 4096,
        "witness_shots": 8192,
        "total_shots": 32768,
        "witness_settings": witness_pairs,
        "fitting_patterns": [p["name"] for p in patterns if p["role"] == "fit"],
        "held_out_patterns": [p["name"] for p in patterns if p["role"] == "held_out"],
        "readout_mitigation": False,
        "submission": "disabled",
        "stop_conditions": [
            "stop if the live calibration differs from the frozen snapshot",
            "stop if the layout or classical wiring changes",
            "stop if fitting residuals or held-out residuals exceed the prespecified team criterion",
        ],
    }


def batched_job_plan(snapshot: Path = SNAPSHOT) -> dict:
    """Build one-job Cluster-22 readout/witness allocation for queue efficiency."""
    plan_data = plan(snapshot)
    patterns = plan_data["patterns"]
    circuits = [f"{row['name']}" for row in patterns]
    circuits += [row["name"] for row in plan_data["witness_settings"]]
    shots = 4096
    if len(circuits) != 8:
        raise ValueError("Batched Cluster-22 job requires six references and two witnesses")
    return {
        "backend": "emerald",
        "calibration_set_id": plan_data["calibration_set_id"],
        "target": 22,
        "layout_logical_order": list(CLUSTER22_LAYOUT),
        "job_count": 1,
        "circuits": circuits,
        "shots_per_circuit": shots,
        "total_shots": len(circuits) * shots,
        "reference_circuits": circuits[:6],
        "witness_circuits": circuits[6:],
        "time_interleave": "references and witness settings in one submitted job",
        "readout_mitigation": False,
        "submission": "disabled",
        "stop_conditions": [
            "stop if calibration differs",
            "stop if physical mapping or wiring changes",
            "stop if no returned raw counts exist",
            "do not submit another size until this batch is analyzed",
        ],
    }


def offline_execute(plan_data: dict | None = None) -> dict:
    plan_data = plan_data or plan()
    patterns = plan_data["patterns"]
    if (plan_data["target"] != 22 or len(patterns) != 6
            or plan_data["reference_shots"] + plan_data["witness_shots"] != 32768):
        raise ValueError("Unexpected readout-pilot allocation")
    simulator = AerSimulator(method="stabilizer", max_parallel_threads=1)
    reference_result = simulator.run(
        reference_circuits(22),
        shots=plan_data["shots_per_pattern_per_block"] * plan_data["time_blocks"],
        seed_simulator=20261213,
    ).result()
    references = []
    for pattern, counts in zip(patterns, reference_result.get_counts(), strict=True):
        size = sum(counts.values())
        dominant = pattern["logical_bits"][::-1]
        references.append({
            "name": pattern["name"],
            "role": pattern["role"],
            "returned_shots": size,
            "dominant_error": 0,
        })
        if set(counts) != {dominant} or size != plan_data["shots_per_pattern_per_block"] * plan_data["time_blocks"]:
            raise ValueError("Offline reference result differs from its prepared pattern")

    witness_result = simulator.run(
        measurements(create_linear_cluster(22, parallel=True)),
        shots=plan_data["witness_shots_per_setting"],
        seed_simulator=20261213,
    ).result()
    counts = witness_result.get_counts()
    bound = estimate(*counts, 22)
    return {
        "calibration_set_id": plan_data["calibration_set_id"],
        "layout_logical_order": plan_data["layout_logical_order"],
        "reference_patterns": references,
        "witness_probabilities": bound.probabilities,
        "witness_score": bound.score,
        "witness_lower95": bound.lower95,
        "submission": "not performed",
    }


def prepare_batch(backend) -> tuple[list[QuantumCircuit], dict]:
    """Compile the baseline Cluster-22 witness and six references for one job."""
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    indices = [names.index(qubit) for qubit in CLUSTER22_LAYOUT]
    edges = {frozenset(edge) for edge in backend.coupling_map.get_edges()}
    if any(frozenset(pair) not in edges for pair in zip(indices, indices[1:])):
        raise ValueError("Cluster-22 layout is unavailable")

    witness = transpile(
        measurements(create_linear_cluster(22, parallel=True)),
        backend=backend,
        initial_layout=indices,
        optimization_level=1,
        seed_transpiler=42,
        num_processes=1,
        routing_method="none",
    )
    references = transpile(
        reference_circuits(22),
        backend=backend,
        initial_layout=indices,
        optimization_level=1,
        seed_transpiler=42,
        num_processes=1,
        routing_method="none",
    )
    if (len(witness) != 2 or len(references) != 6
            or any(c.count_ops().get("cz") != 21 for c in witness)):
        raise ValueError("Unexpected batched circuit structure")

    circuits = [
        witness[0],
        references[0],
        references[1],
        witness[1],
        *references[2:],
    ]
    names_in_order = [
        witness[0].name,
        *(c.name for c in references),
        witness[1].name,
    ]
    for circuit in circuits:
        wires = {
            circuit.find_bit(op.clbits[0]).index: circuit.find_bit(op.qubits[0]).index
            for op in circuit.data if op.operation.name == "measure"
        }
        if wires != dict(enumerate(indices)):
            raise ValueError("Reference or witness classical wiring mismatch")
    plan_data = batched_job_plan()
    plan_data["circuits"] = names_in_order
    plan_data["interleaved_circuit_order"] = [
        witness[0].name,
        references[0].name,
        references[1].name,
        witness[1].name,
        *(c.name for c in references[2:]),
    ]
    plan_data["shots_per_circuit"] = 4096
    plan_data["total_shots"] = 8 * 4096
    return circuits, plan_data


def submit_batch(backend, circuits: list[QuantumCircuit], plan_data: dict,
                 *, execute: bool = False) -> dict:
    if not execute:
        raise RuntimeError("Submission disabled")
    if backend.name != "emerald":
        raise RuntimeError("Expected Emerald")
    directory = ROOT / "results/raw/cluster" / uuid4().hex
    directory.mkdir(parents=False, exist_ok=False)

    def save(name: str, value: dict) -> None:
        with (directory / name).open("x", encoding="utf-8") as handle:
            json.dump(value, handle, indent=2)

    save("plan.json", dict(plan_data, created_utc=datetime.now(timezone.utc).isoformat()))
    try:
        job = backend.run(circuits, shots=4096)
        save("job.json", {"job_id": job.job_id()})
        result = job.result()
        counts = result.get_counts()
        ids = [str(getattr(item, "calibration_set_id", None)) for item in result.results]
        save("raw.json", {"counts": counts, "calibration_ids": ids})
        if (len(counts) != 8 or ids != [plan_data["calibration_set_id"]] * 8
                or any(sum(item.values()) != 4096 for item in counts)):
            raise ValueError("Batch returned wrong circuit count, shots or calibration")
        bound = estimate(counts[0], counts[3], 22)
        estimate_payload = {
            "probabilities": bound.probabilities,
            "shots": bound.shots,
            "score": bound.score,
            "lower95": bound.lower95,
        }
        save("estimate.json", estimate_payload)
        return {
            "directory": str(directory),
            "job_id": job.job_id(),
            "estimate": estimate_payload,
        }
    except Exception as exc:
        save("failure.json", {"error_type": type(exc).__name__})
        raise


def live_batch_summary(directory: Path) -> dict:
    """Recompute the batched witness and reference match rates from raw counts."""
    directory = Path(directory)
    plan_data = json.loads((directory / "plan.json").read_text())
    raw = json.loads((directory / "raw.json").read_text())
    if (len(raw["counts"]) != 8 or len(raw["calibration_ids"]) != 8
            or len(set(raw["calibration_ids"])) != 1):
        raise ValueError("Incomplete or ambiguous batched result")
    if any(sum(counts.values()) != 4096 for counts in raw["counts"]):
        raise ValueError("A batched circuit returned the wrong shot count")
    patterns = [
        ("0000_fit", "0" * 22),
        ("1111_fit", "1" * 22),
        ("0101_validate", "0101" * 5 + "01"),
        ("1010_validate", "1010" * 5 + "10"),
        ("0011_validate", ("0011" * 6)[:22]),
        ("1100_validate", ("1100" * 6)[:22]),
    ]
    reference_indices = (1, 2, 4, 5, 6, 7)
    references = []
    for (name, pattern), index in zip(patterns, reference_indices, strict=True):
        match = sum(value for string, value in raw["counts"][index].items()
                    if string == pattern[::-1]) / 4096
        references.append({"name": name, "match_probability": match})
    witness = estimate(raw["counts"][0], raw["counts"][3], 22)
    if tuple(witness.shots) != (4096, 4096):
        raise ValueError("Witness shot allocation changed")
    return {
        "data_origin": "hardware",
        "backend": "emerald",
        "job_id": json.loads((directory / "job.json").read_text())["job_id"],
        "calibration_set_id": raw["calibration_ids"][0],
        "target": 22,
        "reference_patterns": references,
        "even_pass_probability": witness.probabilities[0],
        "odd_pass_probability": witness.probabilities[1],
        "witness_score": witness.score,
        "one_sided_95pct_lower": witness.lower95,
        "certified_genuine_entanglement": witness.lower95 > 0.5,
        "postselection": False,
        "readout_mitigation": False,
        "raw_directory": str(directory),
        "layout_logical_order": plan_data["layout_logical_order"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--submit", action="store_true")
    args = parser.parse_args()
    plan_data = batched_job_plan()
    print(json.dumps(plan_data, indent=2))
    if not args.live:
        print(json.dumps({"offline_result": offline_execute(plan())}, indent=2))
        return
    from iqm.qiskit_iqm import IQMProvider
    token = getpass("IQM token (hidden): ").strip()
    if not token:
        raise SystemExit("Empty token")
    provider = IQMProvider(
        "https://resonance.iqm.tech",
        quantum_computer="emerald",
        token=token,
    )
    backend = provider.get_backend()
    current = backend.client.get_dynamic_quantum_architecture(None).calibration_set_id
    if str(current) != plan_data["calibration_set_id"]:
        raise SystemExit("Emerald calibration changed. Refresh the snapshot.")
    backend = provider.get_backend(calibration_set_id=current)
    circuits, plan_data = prepare_batch(backend)
    print(json.dumps({
        "preflight": "matched",
        "plan": plan_data,
        "circuit_count": len(circuits),
    }, indent=2))
    if not args.submit:
        print("Live preflight completed. No job submitted.")
        return
    if input("Type SUBMIT EMERALD CLUSTER22 READOUT to spend credits: ") != "SUBMIT EMERALD CLUSTER22 READOUT":
        print("Cancelled.")
        return
    print(json.dumps(submit_batch(backend, circuits, plan_data, execute=True), indent=2))


if __name__ == "__main__":
    main()
