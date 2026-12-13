"""Offline-only high-risk challenge ideas. No credentials or hardware interface."""
from itertools import product
from math import comb, log, sqrt
from pathlib import Path
import json
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector, partial_trace
from qiskit.circuit.library import StatePreparation
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error
from src.cluster_witness import pauli_measurement_circuit, pauli_expectation
from src.hardware.preflight import best_group, ghz_from_tree, load_edge_benchmark, mock_garnet


def mermin(n):
    edges = load_edge_benchmark()
    group, tree = best_group(edges,n)
    state = ghz_from_tree(group,tree)
    state.barrier()
    rows = []
    for term in product("XY",repeat=n):
        if term.count("Y")%2:
            continue
        circuit = pauli_measurement_circuit(state,term)
        circuit.name = "".join(term)
        rows.append(dict(label=circuit.name,circuit=circuit,shots=256,
                         info=dict(term=circuit.name,sign=(-1)**(term.count("Y")//2))))
    np.random.default_rng(20261213+n).shuffle(rows)
    return group,rows


def mermin_score(rows,counts):
    k = len(rows)
    n = len(rows[0]["label"])
    if k!=2**(n-1) or len(counts)!=k or len({r["label"] for r in rows})!=k:
        raise ValueError("Incomplete XY settings")
    values = []
    for row,h in zip(rows,counts):
        value,shots = pauli_expectation(h,tuple(row["label"]))
        if shots!=row["shots"]:
            raise ValueError("Incorrect shots")
        values.append(row["info"]["sign"]*value)
    # Normalized by the algebraic maximum, with union bound over n=6,7,8.
    mu = sum(values)/k
    return dict(normalized=mu,lower=mu-sqrt(2*log(60)/(k*shots)),threshold=1/sqrt(2))


def parity_ghz(n,x_basis):
    # Alternating data and parity ancillas. Two parallel layers of CX gates.
    c = QuantumCircuit(2*n-1,2*n-1)
    c.h(range(0,2*n-1,2))
    for offset in (0,2):
        for i in range(n-1):
            c.cx(2*i+offset,2*i+1)
    for i in range(n-1):
        c.measure(2*i+1,n+i)
    for i in range(1,n):
        for j in range(i):
            with c.if_test((c.clbits[n+j],1)):
                c.x(2*i)
    if x_basis:
        c.h(range(0,2*n-1,2))
    c.measure(range(0,2*n-1,2),range(n))
    return c


def dicke():
    target = np.array([int(i.bit_count()==2)/sqrt(comb(5,2)) for i in range(32)])
    c = QuantumCircuit(5)
    c.append(StatePreparation(target),range(5))
    # Generic compilation proxy only. Actual LAGRANGE constraints may differ.
    native = transpile(c,basis_gates=["u","cx"],coupling_map=[[0,i] for i in range(1,5)]+
                       [[i,0] for i in range(1,5)],optimization_level=2,seed_transpiler=42)
    psi = Statevector(c)
    bound = max(float(np.linalg.eigvalsh(partial_trace(psi,list(range(k))).data).max())
                for k in (1,2))
    return dict(ideal_overlap=float(abs(np.vdot(psi.data,target))**2),biseparable_bound=bound,
                star_cx=int(native.count_ops().get("cx",0)),depth=native.depth())


def run():
    out = dict(dicke=dicke(),mermin={})
    noise = NoiseModel()
    noise.add_all_qubit_readout_error(ReadoutError([[.985,.015],[.015,.985]]))
    noise.add_all_qubit_quantum_error(depolarizing_error(.006,2),"cx")
    sim = AerSimulator(method="stabilizer",max_parallel_threads=4)
    for n in (6,7,8):
        group,rows = mermin(n)
        circuits = [r["circuit"] for r in rows]
        compiled = transpile(circuits,mock_garnet(load_edge_benchmark()),initial_layout=group,
                             optimization_level=1,routing_method="none",seed_transpiler=42,num_processes=1)
        if any(c.count_ops().get("cz")!=n-1 for c in compiled):
            raise ValueError("Unexpected Mermin routing")
        for model in (None,noise):
            counts = sim.run(circuits,noise_model=model,shots=256,seed_simulator=123).result().get_counts()
            score = mermin_score(rows,counts)
            if model is None and score["normalized"]!=1:
                raise ValueError("Ideal Mermin failed")
        out["mermin"][n] = score
    n = 6
    h = sim.run([parity_ghz(n,b) for b in (False,True)],shots=2048,seed_simulator=42).result().get_counts()
    if any(int(s[-n:],2) not in (0,2**n-1) for s in h[0]) or any(s[-n:].count("1")%2 for s in h[1]):
        raise ValueError("Feedforward failed")
    out["feedforward"] = dict(ideal=True,data=n,ancillas=n-1,cx_layers=2,
                              conditional_x=n*(n-1)//2,hardware_verified=False)
    return out


if __name__=="__main__":
    result = run()
    path = Path("results/simulated/cluster_diagnostics/stretch.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2))
    print(result)
