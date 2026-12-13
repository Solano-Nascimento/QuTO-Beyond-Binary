"""Offline dynamical-decoupling preflight for idle GHZ branches."""

from __future__ import annotations

import argparse

from qiskit.circuit import QuantumCircuit
from qiskit.circuit.library import XGate
from qiskit.transpiler import InstructionDurations, PassManager
from qiskit.transpiler.passes import ALAPScheduleAnalysis, PadDynamicalDecoupling


def build_idle_ghz(n: int, idle_ns: int = 100) -> QuantumCircuit:
    if type(n) is not int or n < 2:
        raise ValueError("n must be at least 2")
    circuit = QuantumCircuit(n)
    circuit.h(0)
    for target in range(1, n):
        circuit.cx(0, target)
    circuit.delay(idle_ns, range(n), unit="ns")
    circuit.measure_all()
    return circuit


def dd_preflight(n: int = 14, idle_ns: int = 100) -> dict:
    circuit = build_idle_ghz(n, idle_ns)
    durations = InstructionDurations([
        ("h", None, 50),
        ("cx", None, 300),
        ("x", None, 50),
        ("measure", None, 1000),
    ], dt=1e-9)
    baseline = PassManager([ALAPScheduleAnalysis(durations)]).run(circuit)
    dd = PassManager([
        ALAPScheduleAnalysis(durations),
        PadDynamicalDecoupling(durations, [XGate(), XGate()]),
    ]).run(circuit)
    baseline_delays = sum(inst.operation.name == "delay" for inst in baseline.data)
    dd_delays = sum(inst.operation.name == "delay" for inst in dd.data)
    dd_x = sum(inst.operation.name == "x" for inst in dd.data)
    if baseline_delays == 0:
        raise ValueError("Expected idle delays in baseline")
    return {
        "n": n,
        "idle_ns": idle_ns,
        "baseline_delays": baseline_delays,
        "dd_delays": dd_delays,
        "dd_x_gates": dd_x,
        "baseline_depth": baseline.depth(),
        "dd_depth": dd.depth(),
        "submission": "disabled",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[14, 15])
    parser.add_argument("--idle-ns", type=int, default=100)
    args = parser.parse_args()
    for n in args.sizes:
        print(dd_preflight(n, args.idle_ns))


if __name__ == "__main__":
    main()
