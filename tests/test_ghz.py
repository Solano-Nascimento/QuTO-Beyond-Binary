"""Positive, negative, routing, and raw persistence checks for GHZ work."""

from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from iqm.qiskit_iqm import IQMFakeAdonis, IQMFakeApollo, IQMFakeAphrodite
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, state_fidelity
from qiskit_aer import AerSimulator
from qiskit_aer.library import SetDensityMatrix

from src.ghz import create_ghz, ghz_entangling_edges
from src.ghz_analysis import (
    pooled_hoeffding_bound, summarize_single_run, summarize_runs, write_hardware_submission,
    write_submission_template,
)
from src.ghz_experiments import experiment_plan, run_ghz_experiment
from src.ghz_lagrange import compare_transpilation, lagrange_star_layout
from src.ghz_noise import GHZNoise, ideal_readout_only_witness, simulate_ghz
from src.ghz_resonance import profile_ghz_on_iqm_backend
from src.ghz_witness import (
    GME_THRESHOLD, estimate_witness, hoeffding_fidelity_lower_bound,
    x_measurement_circuit, z_measurement_circuit,
)


def exact_witness(state: DensityMatrix) -> float:
    """Calculate the witness from exact Z and X probabilities."""
    n_qubits = state.num_qubits
    z_probabilities = state.probabilities_dict()
    p_z = z_probabilities.get("0" * n_qubits, 0) + z_probabilities.get("1" * n_qubits, 0)
    hadamards = QuantumCircuit(n_qubits)
    hadamards.h(range(n_qubits))
    x_probabilities = state.evolve(hadamards).probabilities_dict()
    p_x = sum(probability for outcome, probability in x_probabilities.items()
              if outcome.count("1") % 2 == 0)
    return float(p_z + p_x - 1)


class TestGHZ(unittest.TestCase):
    def test_statevector_fidelity_for_2_3_5(self) -> None:
        for n_qubits in (2, 3, 5):
            with self.subTest(n_qubits=n_qubits):
                circuit = create_ghz(n_qubits)
                self.assertEqual(circuit.num_clbits, 0)
                self.assertNotIn("measure", circuit.count_ops())
                ideal = (Statevector.from_label("0" * n_qubits)
                         + Statevector.from_label("1" * n_qubits)) / np.sqrt(2)
                self.assertAlmostEqual(state_fidelity(Statevector(circuit), ideal), 1.0, places=12)

    def test_ideal_two_setting_sampling(self) -> None:
        for n_qubits in (2, 3, 5):
            with self.subTest(n_qubits=n_qubits):
                state = create_ghz(n_qubits)
                circuits = [z_measurement_circuit(state), x_measurement_circuit(state)]
                result = AerSimulator().run(circuits, shots=1024, seed_simulator=1234).result()
                estimate = estimate_witness(result.get_counts(0), result.get_counts(1), n_qubits)
                self.assertEqual((estimate.p_z, estimate.p_x, estimate.fidelity_lower_bound),
                                 (1.0, 1.0, 1.0))
                self.assertEqual((estimate.shots_z, estimate.shots_x), (1024, 1024))
                self.assertGreater(hoeffding_fidelity_lower_bound(estimate), GME_THRESHOLD)

    def test_product_and_classical_mixture_exact_and_sampled(self) -> None:
        n_qubits = 5
        zero = DensityMatrix.from_label("0" * n_qubits)
        one = DensityMatrix.from_label("1" * n_qubits)
        mixture = DensityMatrix((zero.data + one.data) / 2)
        for name, state, density in (
            ("product", QuantumCircuit(n_qubits), zero),
            ("classical_mixture", self._mixture_circuit(mixture), mixture),
        ):
            with self.subTest(control=name):
                self.assertAlmostEqual(exact_witness(density), GME_THRESHOLD, places=12)
                simulator = AerSimulator(method="density_matrix")
                result = simulator.run(
                    [z_measurement_circuit(state), x_measurement_circuit(state)],
                    shots=1024, seed_simulator=2026,
                ).result()
                estimate = estimate_witness(result.get_counts(0), result.get_counts(1), n_qubits)
                self.assertLess(abs(estimate.fidelity_lower_bound - GME_THRESHOLD), 0.08)
                self.assertLess(hoeffding_fidelity_lower_bound(estimate), GME_THRESHOLD)

    @staticmethod
    def _mixture_circuit(mixture: DensityMatrix) -> QuantumCircuit:
        circuit = QuantumCircuit(mixture.num_qubits)
        circuit.append(SetDensityMatrix(mixture), range(mixture.num_qubits))
        return circuit

    def test_counts_validation_includes_all_outcomes(self) -> None:
        estimate = estimate_witness({"00": 4, "11": 4, "01": 2}, {"00": 5, "11": 3, "01": 2}, 2)
        self.assertAlmostEqual(estimate.p_z, 0.8)
        self.assertAlmostEqual(estimate.p_x, 0.8)
        self.assertAlmostEqual(estimate.fidelity_lower_bound, 0.6)
        with self.assertRaises(ValueError):
            estimate_witness({"00": 2, "2x": 1}, {"00": 3}, 2)

    def test_fake_backend_star_mapping_and_comparison(self) -> None:
        backend = IQMFakeAdonis()
        layout = lagrange_star_layout(backend)
        self.assertEqual(backend.index_to_qubit_name(layout[0]), "QB3")
        comparison = compare_transpilation(backend)
        for basis in ("Z", "X"):
            metrics = comparison["star_mapping"][basis]
            self.assertEqual(metrics["physical_mapping"][0]["initial"], "QB3")
            self.assertEqual(metrics["two_qubit_gate_count"], 4)
            self.assertEqual(metrics["swap_operations"], 0)

    def test_execution_guard_plan_and_partial_persistence(self) -> None:
        self.assertEqual(experiment_plan(), {
            "independent_jobs": 10, "circuits_per_job": 2, "circuit_executions": 20,
            "shots_per_circuit": 1024, "total_requested_shots": 20480,
        })
        backend = IQMFakeAdonis()
        with self.assertRaisesRegex(RuntimeError, "disabled"):
            run_ghz_experiment(backend)

        class FakeResult:
            def get_counts(self, index: int) -> dict[str, int]:
                return ({"00000": 512, "11111": 512} if index == 0 else {"00000": 1024})

        class FakeJob:
            def job_id(self) -> str:
                return "simulated-test-job"

            def result(self) -> FakeResult:
                return FakeResult()

        with tempfile.TemporaryDirectory() as temporary, patch.object(
            backend, "run", side_effect=[FakeJob(), RuntimeError("stub failure")]
        ):
            root = Path(temporary)
            with self.assertRaisesRegex(RuntimeError, "submission failed"):
                run_ghz_experiment(
                    backend, independent_runs=2, experiment_id="test_partial",
                    physical_qubits=lagrange_star_layout(backend), output_root=root,
                    execute=True,
                )
            directory = root / "test_partial"
            first = json.loads((directory / "run_001.json").read_text())
            second = json.loads((directory / "run_002.json").read_text())
            self.assertEqual(first["status"], "completed")
            self.assertEqual(first["data_origin"], "simulated")
            self.assertEqual(first["fidelity_lower_bound"], 1.0)
            pilot = summarize_single_run(first)
            self.assertEqual((pilot["p_z"], pilot["p_x"], pilot["fidelity_lower_bound"]),
                             (1.0, 1.0, 1.0))
            self.assertGreater(pilot["one_sided_confidence_lower_bound"], GME_THRESHOLD)
            self.assertEqual(pilot["sample_standard_deviation_ddof1"], "N/A")
            self.assertEqual(pilot["margin"], "N/A")
            self.assertEqual(pilot["raw_counts"]["Z"], first["settings"]["Z"]["raw_counts"])
            self.assertEqual(second["status"], "submission_failed")
            with self.assertRaises(ValueError):
                summarize_single_run(second)
            with (directory / "run_001.csv").open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 2)
            self.assertEqual(json.loads(rows[0]["raw_counts"]), {"00000": 512, "11111": 512})
            with self.assertRaises(ValueError):
                summarize_runs([first, second])

    def test_zero_sd_margin_and_blank_submission_template(self) -> None:
        records = [
            {"run_id": run_id, "status": "completed", "experiment_id": "simulated",
             "data_origin": "simulated", "fidelity_lower_bound": 1.0}
            for run_id in range(1, 11)
        ]
        summary = summarize_runs(records)
        self.assertEqual(summary["independent_runs"], 10)
        self.assertEqual(summary["sample_standard_deviation_ddof1"], 0.0)
        self.assertIsNone(summary["margin"])
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "submission.csv"
            write_submission_template(path)
            with path.open(newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row["Result (entanglement)"], "")
            self.assertEqual(row["Error bar (of different runs for your result)"], "")
            self.assertEqual(row["Margin"], "")
            rejected_path = Path(temporary) / "not_hardware.csv"
            with self.assertRaisesRegex(ValueError, "real hardware"):
                write_hardware_submission(records, rejected_path)
            self.assertFalse(rejected_path.exists())

    def test_short_shot_job_is_preserved_and_stops(self) -> None:
        backend = IQMFakeAdonis()

        class ShortResult:
            def get_counts(self, index: int) -> dict[str, int]:
                return ({"00000": 512, "11111": 512} if index == 0
                        else {"00000": 1023})

        class ShortJob:
            def job_id(self) -> str:
                return "simulated-short-job"

            def result(self) -> ShortResult:
                return ShortResult()

        with tempfile.TemporaryDirectory() as temporary, patch.object(
            backend, "run", return_value=ShortJob()
        ) as submit:
            with self.assertRaisesRegex(RuntimeError, "shot_mismatch"):
                run_ghz_experiment(
                    backend, independent_runs=2, experiment_id="short_shots",
                    physical_qubits=lagrange_star_layout(backend),
                    output_root=temporary, execute=True,
                )
            directory = Path(temporary) / "short_shots"
            record = json.loads((directory / "run_001.json").read_text())
            self.assertEqual(record["status"], "shot_mismatch")
            self.assertEqual(record["settings"]["X"]["returned_shots"], 1023)
            self.assertEqual(record["settings"]["X"]["raw_counts"], {"00000": 1023})
            self.assertEqual(record["fidelity_lower_bound"], 1.0)
            self.assertFalse((directory / "run_002.json").exists())
            self.assertEqual(submit.call_count, 1)

    def test_pooled_one_sided_bound(self) -> None:
        records = [
            {"run_id": run_id, "status": "completed", "experiment_id": "ideal_sim",
             "data_origin": "simulated", "n_qubits": 5,
             "fidelity_lower_bound": 1.0,
             "settings": {"Z": {"raw_counts": {"00000": 512, "11111": 512}},
                          "X": {"raw_counts": {"00000": 1024}}}}
            for run_id in (1, 2)
        ]
        bound = pooled_hoeffding_bound(records)
        self.assertGreater(bound["one_sided_fidelity_lower_bound"], GME_THRESHOLD)
        self.assertEqual((bound["total_z_shots"], bound["total_x_shots"]), (2048, 2048))

    def test_logical_ghz_topologies_prepare_same_state(self) -> None:
        for n_qubits in (2, 3, 5, 10):
            reference = Statevector(create_ghz(n_qubits))
            for topology in ("star", "chain", "tree"):
                with self.subTest(n_qubits=n_qubits, topology=topology):
                    circuit = create_ghz(n_qubits, topology)
                    self.assertAlmostEqual(state_fidelity(Statevector(circuit), reference), 1.0)
                    self.assertEqual(circuit.count_ops().get("cx", 0), n_qubits - 1)
                    self.assertEqual(circuit.num_clbits, 0)
        self.assertEqual(create_ghz(50, "tree").depth(), 10)
        tree_edges = ghz_entangling_edges(50, "tree")
        self.assertLessEqual(max(sum(a == i or b == i for a, b in tree_edges)
                                 for i in range(50)), 3)
        with self.assertRaises(ValueError):
            create_ghz(5, "invalid")

    def test_stabilizer_scalability_5_to_50(self) -> None:
        for n_qubits in (5, 10, 20, 30, 50):
            for topology in ("star", "chain", "tree"):
                with self.subTest(n_qubits=n_qubits, topology=topology):
                    row = simulate_ghz(n_qubits, topology, shots=128, seed=100 + n_qubits)
                    self.assertEqual(row["simulator_method"], "stabilizer")
                    self.assertEqual(row["data_origin"], "simulated")
                    self.assertEqual(row["fidelity_lower_bound"], 1.0)
                    self.assertEqual((row["shots_z_returned"], row["shots_x_returned"]), (128, 128))

    def test_readout_noise_matches_exact_model(self) -> None:
        for n_qubits in (5, 20, 50):
            with self.subTest(n_qubits=n_qubits):
                row = simulate_ghz(
                    n_qubits, "tree", GHZNoise(readout_0_to_1=0.01, readout_1_to_0=0.01),
                    shots=4096, seed=200 + n_qubits,
                )
                expected = ideal_readout_only_witness(n_qubits, 0.01)
                self.assertLess(abs(row["fidelity_lower_bound"] - expected), 0.05)
        with self.assertRaises(ValueError):
            GHZNoise(two_qubit_depolarizing=-0.1)

    def test_gate_noise_degrades_large_ghz_witness(self) -> None:
        ideal = simulate_ghz(20, "tree", shots=4096, seed=2050)
        noisy = simulate_ghz(20, "tree", GHZNoise(two_qubit_depolarizing=0.05),
                             shots=4096, seed=2050)
        self.assertEqual(ideal["fidelity_lower_bound"], 1.0)
        self.assertLess(noisy["fidelity_lower_bound"], 0.8)

    def test_resonance_preflight_uses_local_backend_metadata_only(self) -> None:
        backend = IQMFakeApollo()
        with patch.object(backend, "run", side_effect=AssertionError("no jobs allowed")):
            profile = profile_ghz_on_iqm_backend(backend, 10)
        self.assertEqual(profile["qpu_jobs_submitted"], 0)
        self.assertEqual(set(profile["profiles"]), {"star", "chain", "tree"})
        for topology in ("star", "chain", "tree"):
            self.assertEqual(len(profile["profiles"][topology]["Z"]["physical_mapping"]), 10)
        with self.assertRaises(ValueError):
            profile_ghz_on_iqm_backend(backend, 21)

        # A 50-qubit circuit on a 54-qubit backend also exercises ancilla-aware
        # physical mapping, which Qiskit 2.1 does not report with its filtered
        # layout helper in every transpilation path.
        large_backend = IQMFakeAphrodite()
        large_profile = profile_ghz_on_iqm_backend(
            large_backend, 50, topologies=("tree",), optimization_level=1
        )
        self.assertEqual(len(large_profile["profiles"]["tree"]["Z"]["physical_mapping"]), 50)


if __name__ == "__main__":
    unittest.main()
