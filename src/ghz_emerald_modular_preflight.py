"""Read-only Emerald modular GHZ planning using Bekzhan's pinned functions.

Calibration CZ fidelity is a planning input to his best_group function, not an
experimentally benchmarked Emerald Bell-pair score or a fidelity prediction.
No backend.run call appears in this module.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
from math import isfinite, log, sqrt
from pathlib import Path
from statistics import mean

from qiskit import qpy, transpile

from src.ghz13_modular_handoff import ROOT, SOURCE_COMMIT, _bekzhan_tree, _canonical_prefix, _preparation_prefix
from src.ghz_bekzhan_witness import native_circuit_fingerprint
from src.ghz_filter import circuits as modular_circuits
from src.ghz_filter import plan
from src.ghz_lagrange import circuit_metrics

OUTPUT = ROOT / "results/processed/ghz/emerald_modular_preflight"
BUDGET = 8192
OPTIMIZATION_LEVEL = 3
SEED_TRANSPILER = 2026


def _best_group(edge_fidelity):
    source = f"{SOURCE_COMMIT}:notebooks/hardware_results.ipynb"
    notebook = json.loads(subprocess.check_output(["git", "show", source], cwd=ROOT))
    cell = next("".join(c.get("source", [])) for c in notebook["cells"]
                if "def best_group(n)" in "".join(c.get("source", [])))
    function = next(x for x in ast.parse(cell).body
                    if isinstance(x, ast.FunctionDef) and x.name == "best_group")
    namespace = {"edge_err": {edge: 1 - score for edge, score in edge_fidelity.items()}}
    exec(compile(ast.Module(body=[function], type_ignores=[]), source, "exec"), namespace)
    return namespace["best_group"]


def _metric_tables(backend):
    metric_set = backend.client.get_quality_metric_set(backend._calibration_set_id)
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    index = {name: i for i, name in enumerate(names)}
    tables = {name: {} for name in ("irb", "rb", "readout", "t1", "t2")}
    selected_rows = []
    for observation in metric_set.observations:
        value = observation.value
        if not (isinstance(value, (int, float)) and not isinstance(value, bool)
                and isfinite(float(value))):
            continue
        field = str(observation.dut_field)
        qubits = re.findall(r"QB\d+", field)
        if not qubits or any(name not in index for name in qubits):
            continue
        selected_rows.append({"metric": field, "value": float(value),
                              "unit": str(observation.unit)})
        if len(qubits) == 2 and "cz" in field and field.endswith("fidelity:par=d2"):
            edge = tuple(sorted(index[name] for name in qubits))
            if field.startswith("metrics.irb.cz."):
                tables["irb"][edge] = float(value)
            elif field.startswith("metrics.rb.clifford.uz_cz."):
                tables["rb"][edge] = float(value)
        elif len(qubits) == 1:
            name = qubits[0]
            if field.startswith("metrics.ssro.measure.constant.") and field.endswith(".fidelity"):
                tables["readout"][name] = float(value)
            elif field.endswith(".t1_time"):
                tables["t1"][name] = float(value)
            elif field.endswith(".t2_time"):
                tables["t2"][name] = float(value)
    return tables, selected_rows, len(metric_set.observations)


def _allocation(n):
    equatorial = (BUDGET - BUDGET // 3) // n
    z = BUDGET - n * equatorial
    if equatorial < 1:
        raise ValueError("Shot budget too small")
    penalty = sqrt(log(20) / 2 * (0.25 / z + 1 / (n * equatorial)))
    return {"total_shots": BUDGET, "z_shots": z,
            "shots_per_equatorial_setting": equatorial,
            "equatorial_settings": n, "expected_jobs_for_scalar_shots": 2,
            "one_sided_95pct_penalty": penalty,
            "minimum_score_to_certify_exclusive": 0.5 + penalty}


def prepare(backend):
    """Compile all settings without backend.run; return serializable report and circuits."""
    if backend.name != "emerald":
        raise ValueError("Expected the live IQM Emerald backend")
    calibration_id = backend._calibration_set_id
    current = backend.client.get_dynamic_quantum_architecture()
    if current.calibration_set_id != calibration_id:
        raise ValueError("Backend calibration is not the current default")
    calibration = backend.client.get_calibration_set(calibration_id)
    names = [backend.index_to_qubit_name(i) for i in range(backend.num_qubits)]
    edge_set = {tuple(sorted(edge)) for edge in backend.coupling_map.get_edges()}
    tables, metric_rows, quality_count = _metric_tables(backend)
    if set(edge_set) - set(tables["irb"]):
        raise ValueError("Missing calibrated IRB CZ fidelity for a live coupling")
    best_group = _best_group({edge: tables["irb"][edge] for edge in sorted(edge_set)})
    ghz_tree = _bekzhan_tree()
    report = {
        "data_origin": "live_read_only_emerald_preflight", "qpu_jobs_submitted": 0,
        "backend": backend.name, "active_qubits": backend.num_qubits,
        "available_qubits": names, "available_couplings": len(edge_set),
        "calibration_set_id": str(calibration_id),
        "calibration_created_timestamp": str(calibration.created_timestamp),
        "calibration_end_timestamp": str(calibration.end_timestamp),
        "calibration_observations": len(calibration.observations),
        "quality_observations": quality_count,
        "source_pr": 2, "source_commit": SOURCE_COMMIT,
        "selection_input": "current calibrated IRB CZ fidelity; heuristic, not Emerald Bell-pair benchmark",
        "optimization_level": OPTIMIZATION_LEVEL,
        "seed_transpiler": SEED_TRANSPILER, "sizes": {},
    }
    all_circuits = {}
    for n in (20, 30, 40, 54):
        if n > backend.num_qubits:
            report["sizes"][str(n)] = {"available": False,
                                       "reason": f"{backend.num_qubits} active physical qubits"}
            continue
        group, tree = best_group(n)
        if len(group) != n or len(tree) != n - 1:
            raise ValueError(f"Bekzhan's selector did not return a {n}-qubit tree")
        measured, root, height = ghz_tree(group, tree)
        state = measured.remove_final_measurements(inplace=False)
        logical_edges = [frozenset(group[measured.find_bit(q).index] for q in item.qubits)
                         for item in measured.data if item.operation.name == "cx"]
        expected_edges = {frozenset(edge) for edge in tree}
        if len(logical_edges) != n - 1 or set(logical_edges) != expected_edges:
            raise ValueError(f"Bekzhan's {n}-qubit preparation differs from its tree")
        weights, settings = plan(n, n)
        if weights != (1,) * n:
            raise ValueError("Expected the full modular witness")
        compiled = transpile(modular_circuits(state, n), backend=backend,
                             initial_layout=group, optimization_level=OPTIMIZATION_LEVEL,
                             seed_transpiler=SEED_TRANSPILER)
        ordered = dict(zip((setting.name for setting in settings), compiled, strict=True))
        mapping = [names[i] for i in group]
        prefix = _canonical_prefix(_preparation_prefix(compiled[0]))
        setting_rows = []
        for setting in settings:
            circuit = ordered[setting.name]
            metrics = circuit_metrics(circuit, backend, n)
            two_qubit = [item for item in circuit.data if len(item.qubits) == 2]
            actual_edges = {frozenset(circuit.find_bit(q).index for q in item.qubits)
                            for item in two_qubit}
            measurement = sorted((circuit.find_bit(item.qubits[0]).index,
                                  circuit.find_bit(item.clbits[0]).index)
                                 for item in circuit.data if item.operation.name == "measure")
            if (circuit.name != setting.name or
                    _canonical_prefix(_preparation_prefix(circuit)) != prefix or
                    len(two_qubit) != n - 1 or
                    any(item.operation.name != "cz" for item in two_qubit) or
                    actual_edges != expected_edges or
                    metrics["swap_operations"] != 0 or
                    [item["initial"] for item in metrics["physical_mapping"]] != mapping or
                    [item["final"] for item in metrics["physical_mapping"]] != mapping or
                    measurement != sorted(zip(group, range(n)))):
                raise ValueError(f"Emerald GHZ-{n} {setting.name} failed native preflight")
            setting_rows.append({"name": setting.name, "sign": setting.sign,
                                 "depth": metrics["depth"], "native_cz": n - 1,
                                 "swaps": 0, "fingerprint_sha256":
                                     native_circuit_fingerprint(circuit, backend, n)})
        edge_irb = [tables["irb"][tuple(sorted(edge))] for edge in tree]
        edge_rb = [tables["rb"][tuple(sorted(edge))] for edge in tree]
        readout = [tables["readout"][name] for name in mapping]
        t1 = [tables["t1"][name] for name in mapping]
        t2 = [tables["t2"][name] for name in mapping]
        report["sizes"][str(n)] = {
            "available": True, "physical_mapping_logical_order": mapping,
            "tree_edges_physical": [[names[a], names[b]] for a, b in tree],
            "root_physical": names[root], "tree_height": height,
            "native_cz_per_setting": n - 1,
            "z_depth": setting_rows[0]["depth"],
            "equatorial_depth_range": [min(x["depth"] for x in setting_rows[1:]),
                                       max(x["depth"] for x in setting_rows[1:])],
            "zero_routing_overhead": True,
            "common_native_prefix_sha256": hashlib.sha256(
                json.dumps(prefix, sort_keys=True).encode()).hexdigest(),
            "calibration_quality": {
                "selected_irb_cz_fidelity_min_mean": [min(edge_irb), mean(edge_irb)],
                "selected_rb_cz_fidelity_min_mean": [min(edge_rb), mean(edge_rb)],
                "selected_readout_fidelity_min_mean": [min(readout), mean(readout)],
                "selected_t1_seconds_min_mean": [min(t1), mean(t1)],
                "selected_t2_seconds_min_mean": [min(t2), mean(t2)],
            },
            "shot_allocation": _allocation(n),
            "settings": setting_rows,
            "cz_applications_at_requested_shots": (n - 1) * BUDGET,
        }
        all_circuits[n] = [ordered[setting.name] for setting in settings]
    return report, all_circuits, metric_rows


def save(report, circuits, metric_rows):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for n, items in circuits.items():
        path = OUTPUT / f"ghz{n}_emerald.qpy"
        with path.open("xb") as handle:
            qpy.dump(items, handle)
        report["sizes"][str(n)]["qpy_file"] = path.name
        report["sizes"][str(n)]["qpy_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    with (OUTPUT / "quality_metrics.json").open("x") as handle:
        json.dump({"calibration_set_id": report["calibration_set_id"],
                   "scalar_metrics_for_active_qubits": metric_rows}, handle, indent=2)
        handle.write("\n")
    with (OUTPUT / "emerald_modular_preflight.json").open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
