"""Offline GHZ-13 modular handoff using Bekzhan's pinned Tree implementation.

This module never connects to a provider or submits a job. Pass a live backend
to ``prepare`` in an authenticated kernel for a fresh, read-only circuit check.
"""

from __future__ import annotations

import ast
import hashlib
import json
import subprocess
from collections import deque
from math import isclose, log, remainder, sqrt, tau
from pathlib import Path
from typing import Any

from qiskit import QuantumCircuit, qpy, transpile

from src.ghz_bekzhan_witness import native_circuit_fingerprint
from src.ghz_filter import circuits as modular_circuits
from src.ghz_filter import plan
from src.ghz_lagrange import circuit_metrics

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "results/processed/ghz/bekzhan_pr2_preflight/ghz13_exact_circuit_reference.json"
OUTPUT = ROOT / "results/simulated/ghz/modular_witness_handoff"
SOURCE_COMMIT = "87ce017044c8baa8054c88691f0f397a7a7ca92f"
ORDER = ("Z",) + tuple(f"E{j}" for j in range(13))
SHOTS = {"Z": 2732, **{f"E{j}": 420 for j in range(13)}}
TOTAL_SHOTS = 8192
OPTIMIZATION_LEVEL = 3
SEED_TRANSPILER = 2026


def _bekzhan_tree():
    """Load only ghz_tree from Bekzhan's locally available, pinned PR #2."""
    source = f"{SOURCE_COMMIT}:notebooks/hardware_results.ipynb"
    notebook = json.loads(subprocess.check_output(["git", "show", source], cwd=ROOT))
    cells = ("".join(cell.get("source", [])) for cell in notebook["cells"])
    source_text = next(cell for cell in cells if "def ghz_tree(" in cell)
    function = next(node for node in ast.parse(source_text).body
                    if isinstance(node, ast.FunctionDef) and node.name == "ghz_tree")
    namespace = {"deque": deque, "QuantumCircuit": QuantumCircuit}
    exec(compile(ast.Module(body=[function], type_ignores=[]), source, "exec"), namespace)
    return namespace["ghz_tree"]


def _instruction(instruction, circuit):
    return {
        "name": instruction.operation.name,
        "params": [repr(float(value)) for value in instruction.operation.params],
        "qubits": ([circuit.find_bit(q).index for q in instruction.qubits]),
        "clbits": [circuit.find_bit(c).index for c in instruction.clbits],
    }


def _preparation_prefix(circuit):
    prefix = []
    for instruction in circuit.data:
        if instruction.operation.name == "barrier":
            break
        prefix.append(_instruction(instruction, circuit))
    else:
        raise ValueError(f"{circuit.name} has no preparation fence")
    return prefix


def _canonical_prefix(prefix):
    """CZ is symmetric: operand order does not change its native action."""
    return [{**item, "qubits": sorted(item["qubits"])} if item["name"] == "cz" else item
            for item in prefix]


def prepare(backend: Any) -> tuple[dict[str, QuantumCircuit], dict[str, Any]]:
    """Compile and reject any mismatch in the 14 exact native circuits."""
    reference = json.loads(REFERENCE.read_text())
    if reference["source_commit"] != SOURCE_COMMIT or reference["n_qubits"] != 13:
        raise ValueError("Pinned PR #2 reference changed")
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    by_name = {name: index for index, name in enumerate(names)}
    mapping = reference["physical_mapping"]
    if len(by_name) != len(names) or not set(mapping) <= by_name.keys():
        raise ValueError("Backend does not expose the selected 13 qubits")
    group = [by_name[name] for name in mapping]
    tree = [tuple(by_name[name] for name in edge)
            for edge in reference["tree_edges_physical"]]
    expected_edges = {frozenset(edge) for edge in tree}
    if len(expected_edges) != 12 or not expected_edges <= {
        frozenset(edge) for edge in backend.coupling_map.get_edges()
    }:
        raise ValueError("Backend topology does not contain Bekzhan's selected tree")
    measured, root, height = _bekzhan_tree()(group, tree)
    if measured.num_qubits != 13:
        raise ValueError("Bekzhan's preparation has the wrong width")
    logical_edges = [frozenset(group[measured.find_bit(q).index] for q in item.qubits)
                     for item in measured.data if item.operation.name == "cx"]
    if len(logical_edges) != 12 or set(logical_edges) != expected_edges:
        raise ValueError("Bekzhan's preparation differs from the selected tree")
    state = measured.remove_final_measurements(inplace=False)
    compiled = transpile(
        modular_circuits(state, 13), backend=backend, initial_layout=group,
        optimization_level=OPTIMIZATION_LEVEL, seed_transpiler=SEED_TRANSPILER,
    )
    circuits = dict(zip(ORDER, compiled, strict=True))
    weights, settings = plan(13, 13)
    if weights != (1,) * 13 or sum(SHOTS.values()) != TOTAL_SHOTS:
        raise ValueError("Frozen protocol is inconsistent")
    prefix = _preparation_prefix(circuits["Z"])
    if not prefix or sum(item["name"] == "cz" for item in prefix) != 12:
        raise ValueError("Native preparation prefix is invalid")
    expected_named_edges = {frozenset(edge) for edge in reference["tree_edges_physical"]}
    entries = []
    for setting in settings:
        name, circuit = setting.name, circuits[setting.name]
        metrics = circuit_metrics(circuit, backend, 13)
        two_qubit = [item for item in circuit.data if len(item.qubits) == 2]
        actual_edges = {
            frozenset(backend.index_to_qubit_name(circuit.find_bit(q).index)
                      for q in item.qubits) for item in two_qubit
        }
        measurement_map = sorted((circuit.find_bit(item.qubits[0]).index,
                                  circuit.find_bit(item.clbits[0]).index)
                                 for item in circuit.data if item.operation.name == "measure")
        if (circuit.name != name or circuit.num_clbits != 13 or
                circuit.metadata.get("basis") != name or
                tuple(circuit.metadata.get("angles", ())) != setting.angles or
                circuit.metadata.get("sign") != setting.sign or
                _preparation_prefix(circuit) != prefix or
                len(two_qubit) != 12 or
                any(item.operation.name != "cz" for item in two_qubit) or
                actual_edges != expected_named_edges or
                metrics["depth"] != (10 if name == "Z" else 11) or
                metrics["swap_operations"] != 0 or
                [item["initial"] for item in metrics["physical_mapping"]] != mapping or
                [item["final"] for item in metrics["physical_mapping"]] != mapping or
                measurement_map != sorted(zip(group, range(13)))):
            raise ValueError(f"{name} failed the exact circuit preflight")
        entries.append({
            "setting": name, "shots": SHOTS[name], "sign": setting.sign,
            "angles_radians": list(setting.angles), "depth": metrics["depth"],
            "native_cz": 12, "swaps": 0,
            "native_circuit_sha256": native_circuit_fingerprint(circuit, backend, 13),
            "physical_to_classical": [list(pair) for pair in measurement_map],
        })
    prefix_hash = hashlib.sha256(json.dumps(prefix, sort_keys=True).encode()).hexdigest()
    penalty = sqrt(log(20) / 2 * (
        0.25 / SHOTS["Z"] + sum(1 / (13 * 13 * SHOTS[name]) for name in ORDER[1:])
    ))
    manifest = {
        "data_origin": "offline_circuit_preflight", "qpu_jobs_submitted": 0,
        "backend": backend.name, "source_pr": 2, "source_commit": SOURCE_COMMIT,
        "reference_calibration_set_id": reference["calibration_set_id"],
        "live_calibration_required_before_execution": True,
        "physical_mapping_logical_order": mapping,
        "logical_to_classical": list(range(13)),
        "tree_edges_physical": reference["tree_edges_physical"],
        "root_physical": backend.index_to_qubit_name(root), "tree_height": height,
        "topology": "tree", "n_qubits": 13, "k": 13,
        "optimization_level": OPTIMIZATION_LEVEL, "seed_transpiler": SEED_TRANSPILER,
        "native_preparation_prefix_sha256": prefix_hash,
        "ordered_settings": list(ORDER), "total_requested_shots": TOTAL_SHOTS,
        "settings": entries,
        "submission_batches": [
            {"settings": ["Z"], "shots_per_circuit": 2732},
            {"settings": list(ORDER[1:]), "shots_per_circuit": 420},
        ],
        "independent_matched_runs": 1, "expected_qpu_job_ids": 2,
        "heralding_mode": "NONE", "postselection": False, "readout_mitigation": False,
        "confidence": {
            "estimator": "src.ghz_filter.estimate", "alpha": 0.05,
            "rule": "one-sided direct Hoeffding; certify iff lower > 0.5",
            "penalty": penalty,
            "minimum_score_to_certify_exclusive": 0.5 + penalty,
        },
    }
    return circuits, manifest


def _same_native_operations(fresh, archived):
    """Compare every native operand and angle for offline replay only."""
    if not isclose(remainder(float(fresh.global_phase - archived.global_phase), tau),
                   0.0, abs_tol=1e-14):
        return False
    def operations(circuit):
        return _canonical_prefix([_instruction(op, circuit) for op in circuit.data])
    a, b = operations(fresh), operations(archived)
    if len(a) != len(b):
        return False
    for left, right in zip(a, b):
        x, y = left.pop("params"), right.pop("params")
        if (left != right or len(x) != len(y) or
                any(not isclose(float(p), float(q), rel_tol=0, abs_tol=1e-15)
                    for p, q in zip(x, y))):
            return False
    return True


def check_against_frozen(
    backend: Any, frozen_manifest: dict[str, Any]
) -> tuple[dict[str, QuantumCircuit], dict[str, Any]]:
    """Fresh read-only compilation gate before any live submission."""
    circuits, current = prepare(backend)
    # Some platforms round transpiled rotation angles differently. Replay the
    # exact QPY only on the offline mock. Live preflight remains byte-strict.
    from iqm.qiskit_iqm.fake_backends.iqm_fake_backend import IQMFakeBackend
    if type(backend) is IQMFakeBackend and backend.name == "IQMFakeGarnetBackend" and any(
        a["native_circuit_sha256"] != b["native_circuit_sha256"]
        for a, b in zip(current["settings"], frozen_manifest["settings"], strict=True)
    ):
        qpy_path = OUTPUT / frozen_manifest["qpy_file"]
        if hashlib.sha256(qpy_path.read_bytes()).hexdigest() != frozen_manifest["qpy_sha256"]:
            raise ValueError("Frozen QPY reference hash differs")
        with qpy_path.open("rb") as handle:
            archived = qpy.load(handle)
        for name, reference, entry in zip(ORDER, archived, current["settings"], strict=True):
            if reference.name != name or not _same_native_operations(circuits[name], reference):
                raise ValueError(f"{name} native instructions differ from frozen QPY")
            circuits[name] = reference
            entry["native_circuit_sha256"] = native_circuit_fingerprint(reference, backend, 13)
        prefix = _preparation_prefix(circuits["Z"])
        current["native_preparation_prefix_sha256"] = hashlib.sha256(
            json.dumps(prefix, sort_keys=True).encode()).hexdigest()
        current["offline_qpy_replay"] = True
    for key in ("physical_mapping_logical_order", "logical_to_classical",
                "tree_edges_physical",
                "ordered_settings", "submission_batches", "confidence"):
        if current[key] != frozen_manifest[key]:
            raise ValueError(f"Live preflight differs from frozen {key}")
    if current["native_preparation_prefix_sha256"] != frozen_manifest["native_preparation_prefix_sha256"]:
        qpy_path = OUTPUT / frozen_manifest["qpy_file"]
        if hashlib.sha256(qpy_path.read_bytes()).hexdigest() != frozen_manifest["qpy_sha256"]:
            raise ValueError("Frozen QPY reference hash differs")
        with qpy_path.open("rb") as handle:
            reference_circuit = qpy.load(handle)[0]
        if (_canonical_prefix(_preparation_prefix(circuits["Z"])) !=
                _canonical_prefix(_preparation_prefix(reference_circuit))):
            raise ValueError("Live native preparation prefix differs from frozen reference")
        current["canonical_prefix_equivalent_to_frozen"] = True
    for now, expected in zip(current["settings"], frozen_manifest["settings"], strict=True):
        for key in ("setting", "shots", "sign", "angles_radians", "depth",
                    "native_cz", "swaps", "native_circuit_sha256",
                    "physical_to_classical"):
            if now[key] != expected[key]:
                raise ValueError(f"Live preflight differs in {now['setting']} {key}")
    return circuits, current


def unequal_shot_batches(
    circuits: dict[str, QuantumCircuit], manifest: dict[str, Any]
) -> tuple[tuple[tuple[QuantumCircuit, ...], int], ...]:
    """Materialize the two validated batches for Bekzhan's future executor."""
    if list(circuits) != list(ORDER) or manifest["ordered_settings"] != list(ORDER):
        raise ValueError("Circuit order differs from the frozen witness")
    if manifest["submission_batches"] != [
        {"settings": ["Z"], "shots_per_circuit": 2732},
        {"settings": list(ORDER[1:]), "shots_per_circuit": 420},
    ]:
        raise ValueError("Unequal-shot batch plan differs from the frozen witness")
    return tuple((tuple(circuits[name] for name in batch["settings"]),
                  batch["shots_per_circuit"])
                 for batch in manifest["submission_batches"])


def main() -> None:
    """Save fake-Garnet circuits and their manifest; no backend.run call."""
    from iqm.qiskit_iqm import IQMFakeGarnet

    circuits, manifest = prepare(IQMFakeGarnet())
    OUTPUT.mkdir(parents=True, exist_ok=True)
    qpy_path = OUTPUT / "ghz13_modular_fake_garnet.qpy"
    with qpy_path.open("wb") as handle:
        qpy.dump([circuits[name] for name in ORDER], handle)
    manifest["qpy_file"] = qpy_path.name
    manifest["qpy_sha256"] = hashlib.sha256(qpy_path.read_bytes()).hexdigest()
    (OUTPUT / "ghz13_modular_handoff.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
