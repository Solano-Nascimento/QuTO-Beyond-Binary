"""Offline LAGRANGE Pauli tomography. No provider or submission code."""
import hashlib
import json
from itertools import product
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from .ghz import create_ghz
from .ghz_witness import estimate_witness

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = (2, 0, 1, 3, 4)  # physical QB number minus one, in logical order
SETTINGS = tuple(map("".join, product("XYZ", repeat=5)))  # q0 first
TARGET = Statevector.from_instruction(create_ghz(5, "star")).data
PAYLOAD = "14143f3a61080a5eb0e1de15d8432a850554471b6b93a72ee4368fac06f8961c"


def circuits():
    """Replay the submitted Z prefix. Physical wire i is QBi+1."""
    path = ROOT / "results/processed/ghz/lagrange_pilot_hash_audit/retrieved_job_circuits.json"
    archived = json.loads(path.read_text())["jobs"][0]["circuits"]
    encoded = json.dumps(archived, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(encoded).hexdigest() != PAYLOAD:
        raise ValueError("Unexpected archived payload")
    ops = archived[0]["instructions"]
    prep = QuantumCircuit(5, 5)
    for op in ops[:-5]:
        wires = [int(q[2:]) - 1 for q in op["locus"]]
        if op["name"] == "prx":
            prep.r(op["args"]["angle"], op["args"]["phase"], *wires)
        elif op["name"] == "cz":
            prep.cz(*wires)
        else:
            raise ValueError(op["name"])
    for j, q in enumerate(LAYOUT):
        m = ops[-5+j]
        if m["locus"] != [f"QB{q+1}"] or m["args"]["key"] != f"c_5_0_{j}":
            raise ValueError("Archived measurement order changed")
    # Archived native prefix prepares GHZ minus. Restore logical plus by
    # conjugating the root analyser by Z (flip its X and Y axes).
    check = prep.copy()
    check.z(LAYOUT[0])
    if not Statevector.from_instruction(check).equiv(TARGET):
        raise ValueError("Native frame mismatch")
    result = {}
    for s in SETTINGS:
        qc = prep.copy(name="T_" + s)
        for j, (axis, q) in enumerate(zip(s, LAYOUT)):
            if axis != "Z":
                phase = -np.pi / 2 if axis == "X" else 0.
                qc.r(np.pi / 2, phase + (np.pi if j == 0 else 0.), q)
        qc.measure(list(LAYOUT), range(5))
        result[s] = qc
    return result


def historical():
    records = sorted((ROOT / "results/raw/ghz").glob("ghz5_lagrange_*/run_[0-9][0-9][0-9].json"))
    scores = []
    for path in records:
        settings = json.loads(path.read_text())["settings"]
        scores.append(estimate_witness(*(settings[a]["raw_counts"] for a in "ZX"), 5)
                      .fidelity_lower_bound)
    if len(scores) != 10:
        raise ValueError("Expected ten archived runs")
    return float(np.mean(scores))


def reconstruct(counts, shots=1024):
    """Input keys q0..q4 for settings and c4..c0 for histogram strings."""
    if set(counts) != set(SETTINGS) or shots <= 0:
        raise ValueError("Require one complete equal-shot campaign")
    parity = np.array([[(-1)**((i & mask).bit_count()) for i in range(32)]
                       for mask in range(32)])
    sums = np.zeros((4,)*5)
    num = np.zeros_like(sums)
    for s, hist in counts.items():
        vec = np.zeros(32)
        for key, v in hist.items():
            if (len(key) != 5 or set(key)-set("01") or
                    not isinstance(v, (int, np.integer)) or v < 0):
                raise ValueError("Invalid raw histogram")
            vec[int(key, 2)] = v
        if vec.sum() != shots:
            raise ValueError("Unequal or missing shots")
        for mask, value in enumerate(parity @ vec / shots):
            idx = tuple("IXYZ".index(s[j]) if mask & (1 << j) else 0
                        for j in reversed(range(5)))
            sums[idx] += value
            num[idx] += 1
    paulis = np.array([np.eye(2), [[0, 1], [1, 0]], [[0, -1j], [1j, 0]],
                       [[1, 0], [0, -1]]])
    tensor = sums / num
    for _ in range(5):
        tensor = np.tensordot(tensor, paulis, axes=(0, 0))
    rho = tensor.transpose(0,2,4,6,8,1,3,5,7,9).reshape(32, 32) / 32
    # Frobenius projection onto PSD trace-one matrices via simplex projection.
    vals, u = np.linalg.eigh(rho)
    shift = np.max((np.cumsum(vals[::-1])-1) / np.arange(1, 33))
    physical = (u * np.maximum(vals-shift, 0)) @ u.conj().T
    return rho, physical


def analyze(counts, shots=1024):
    linear, physical = reconstruct(counts, shots)
    witness = estimate_witness(counts["ZZZZZ"], counts["XXXXX"], 5)
    return dict(linear_F=float(np.vdot(TARGET, linear @ TARGET).real),
                projected_F=float(np.vdot(TARGET, physical @ TARGET).real),
                witness=witness.fidelity_lower_bound,
                min_eigenvalue=float(np.linalg.eigvalsh(linear)[0]))


def synthetic(settings, shots=1024, seed=5):
    """Sample native circuits, global white noise and a separable |00000>."""
    rng = np.random.default_rng(seed)
    data = {label: {} for label in ("ideal", "white20", "zero")}
    for s, qc in settings.items():
        p = Statevector.from_instruction(qc.remove_final_measurements(inplace=False)).probabilities(
            qargs=list(LAYOUT))
        zero = np.array([all(a != "Z" or not (i >> j & 1) for j,a in enumerate(s))
                         for i in range(32)], dtype=float)
        for label, prob in zip(data, (p, .8*p+.2/32, zero/zero.sum())):
            data[label][s] = {format(i, "05b"): int(v) for i,v in
                              enumerate(rng.multinomial(shots, prob)) if v}
    return data
