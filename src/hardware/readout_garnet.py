"""Offline plan for a same-job Garnet readout and witness experiment."""

from __future__ import annotations

import argparse
import json

from qiskit import QuantumCircuit

from src.cluster import create_linear_cluster
from src.cluster_two import measurements


def readout_patterns(n: int = 15) -> tuple[dict[str, str], ...]:
    if type(n) is not int or n < 2:
        raise ValueError("n must be at least 2")
    patterns = (
        ("0000_fit", "0" * n),
        ("1111_fit", "1" * n),
        ("0101_validate", ("0101" * ((n + 3) // 4))[:n]),
        ("1010_validate", ("1010" * ((n + 3) // 4))[:n]),
        ("0011_validate", ("0011" * ((n + 3) // 4))[:n]),
        ("1100_validate", ("1100" * ((n + 3) // 4))[:n]),
    )
    return tuple(
        dict(name=name, logical_bits=bits,
             role="fit" if "fit" in name else "held_out")
        for name, bits in patterns
    )


def reference_circuits(n: int = 15) -> list[QuantumCircuit]:
    circuits = []
    for pattern in readout_patterns(n):
        circuit = QuantumCircuit(n, n, name=pattern["name"])
        for logical, bit in enumerate(pattern["logical_bits"]):
            if bit == "1":
                circuit.x(logical)
        circuit.barrier()
        circuit.measure(range(n), range(n))
        circuit.metadata = {
            "reference_role": pattern["role"],
            "logical_bits": pattern["logical_bits"],
        }
        circuits.append(circuit)
    return circuits


def plan(n: int = 15, shots_per_circuit: int = 2048) -> dict:
    if type(n) is not int or n < 2 or type(shots_per_circuit) is not int or shots_per_circuit < 1:
        raise ValueError("Invalid readout plan")
    witness = measurements(create_linear_cluster(n, parallel=True))
    patterns = readout_patterns(n)
    return {
        "backend": "garnet",
        "n": n,
        "patterns": list(patterns),
        "reference_circuits": len(patterns),
        "witness_circuits": len(witness),
        "circuits": len(patterns) + len(witness),
        "shots_per_circuit": shots_per_circuit,
        "total_shots": (len(patterns) + len(witness)) * shots_per_circuit,
        "fitting_patterns": [row["name"] for row in patterns if row["role"] == "fit"],
        "held_out_patterns": [row["name"] for row in patterns if row["role"] == "held_out"],
        "readout_mitigation": False,
        "processed_row_requires_same_calibration": True,
        "submission": "disabled",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=15)
    parser.add_argument("--shots", type=int, default=2048)
    args = parser.parse_args()
    print(json.dumps(plan(args.n, args.shots), indent=2))


if __name__ == "__main__":
    main()
