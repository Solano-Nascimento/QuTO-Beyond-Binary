"""Two-setting witnesses for bipartite graph states."""

from __future__ import annotations

from dataclasses import dataclass
from math import log, sqrt
from statistics import mean, stdev

import numpy as np
from qiskit import QuantumCircuit

from src.cluster_witness import pauli_expectation, pauli_measurement_circuit
from src.ghz_witness import _normalise_counts


def validate_edges(n: int, edges: list[tuple[int, int]]) -> tuple[tuple[tuple[int, int], ...], tuple[tuple[int, ...], ...]]:
    if type(n) is not int or n < 2:
        raise ValueError("n must be an integer of at least 2")
    adjacency = [set() for _ in range(n)]
    clean = []
    for edge in edges:
        if (not isinstance(edge, tuple) or len(edge) != 2
                or any(type(q) is not int or not 0 <= q < n for q in edge)):
            raise ValueError("Invalid graph edge")
        a, b = edge
        if a == b or (b, a) in clean:
            raise ValueError("Graph must be simple and undirected")
        clean.append((a, b))
        adjacency[a].add(b)
        adjacency[b].add(a)
    return tuple(sorted(tuple(sorted(e)) for e in clean)), tuple(tuple(sorted(v)) for v in adjacency)


def graph_state(n: int, edges: list[tuple[int, int]]) -> QuantumCircuit:
    clean, _ = validate_edges(n, edges)
    circuit = QuantumCircuit(n, name="GRAPH_STATE")
    circuit.h(range(n))
    for a, b in clean:
        circuit.cz(a, b)
    return circuit


def grid_edges(rows: int, columns: int) -> tuple[tuple[int, int], ...]:
    if type(rows) is not int or type(columns) is not int or rows < 1 or columns < 1:
        raise ValueError("Grid dimensions must be positive integers")
    edges = []
    for row in range(rows):
        for column in range(columns):
            vertex = row * columns + column
            if column + 1 < columns:
                edges.append((vertex, vertex + 1))
            if row + 1 < rows:
                edges.append((vertex, vertex + columns))
    return tuple(edges)


def bipartition(n: int, edges: list[tuple[int, int]]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    _, adjacency = validate_edges(n, edges)
    color = [-1] * n
    for root in range(n):
        if color[root] != -1:
            continue
        color[root] = 0
        stack = [root]
        while stack:
            vertex = stack.pop()
            for neighbor in adjacency[vertex]:
                if color[neighbor] == -1:
                    color[neighbor] = 1 - color[vertex]
                    stack.append(neighbor)
                elif color[neighbor] == color[vertex]:
                    raise ValueError("Graph is not bipartite")
    even = tuple(i for i, value in enumerate(color) if value == 0)
    odd = tuple(i for i, value in enumerate(color) if value == 1)
    return even, odd


def stabilizer_generators(n: int, edges: list[tuple[int, int]]) -> tuple[tuple[str, ...], ...]:
    _, adjacency = validate_edges(n, edges)
    generators = []
    for vertex in range(n):
        row = ["I"] * n
        row[vertex] = "X"
        for neighbor in adjacency[vertex]:
            row[neighbor] = "Z"
        generators.append(tuple(row))
    return tuple(generators)


def graph_state_measurements(n: int, edges: list[tuple[int, int]]) -> tuple[QuantumCircuit, QuantumCircuit]:
    even, odd = bipartition(n, edges)
    state = graph_state(n, edges)
    circuits = []
    for selected in (even, odd):
        prep = state.copy()
        prep.barrier()
        circuit = QuantumCircuit(n, n, name=f"graph_{''.join('X' if i in selected else 'Z' for i in range(n))}")
        circuit.compose(prep, inplace=True)
        for vertex in range(n):
            if vertex not in selected:
                continue
        for vertex in range(n):
            if vertex in selected:
                circuit.h(vertex)
        circuit.measure(range(n), range(n))
        circuits.append(circuit)
    return tuple(circuits)


@dataclass(frozen=True)
class GraphStateBound:
    probabilities: tuple[float, float]
    shots: tuple[int, int]
    score: float
    lower95: float


def evaluate_graph_state(even_counts: dict[str, int],
                         odd_counts: dict[str, int],
                         n: int,
                         edges: list[tuple[int, int]]) -> GraphStateBound:
    even, odd = bipartition(n, edges)
    clean_edges, adjacency = validate_edges(n, edges)
    del clean_edges
    probabilities = []
    sizes = []
    for selected, counts in ((even, even_counts), (odd, odd_counts)):
        normalized, size = _normalise_counts(counts, n)
        passed = 0
        for outcome, count in normalized.items():
            bits = [int(bit) for bit in reversed(outcome)]
            if all(
                sum([bits[vertex]] + [bits[neighbor] for neighbor in adjacency[vertex]]) % 2 == 0
                for vertex in selected
            ):
                passed += count
        probabilities.append(passed / size)
        sizes.append(size)
    score = sum(probabilities) - 1
    penalty = sqrt(log(20) / 2 * sum(1 / shots for shots in sizes))
    return GraphStateBound(tuple(probabilities), tuple(sizes), score, score - penalty)


def signed_graph_term(n: int, edges: list[tuple[int, int]], mask: int) -> tuple[int, tuple[str, ...]]:
    _, adjacency = validate_edges(n, edges)
    if type(mask) is not int or not 0 <= mask < (1 << n):
        raise ValueError("Invalid generator mask")

    phase = 1 + 0j
    term = ("I",) * n
    pauli = {
        ("I", "I"): (1, "I"), ("I", "X"): (1, "X"), ("I", "Y"): (1, "Y"), ("I", "Z"): (1, "Z"),
        ("X", "I"): (1, "X"), ("Y", "I"): (1, "Y"), ("Z", "I"): (1, "Z"),
        ("X", "X"): (1, "I"), ("Y", "Y"): (1, "I"), ("Z", "Z"): (1, "I"),
        ("X", "Y"): (1j, "Z"), ("Y", "X"): (-1j, "Z"),
        ("Y", "Z"): (1j, "X"), ("Z", "Y"): (-1j, "X"),
        ("Z", "X"): (1j, "Y"), ("X", "Z"): (-1j, "Y"),
    }
    for vertex in range(n):
        if not (mask & (1 << vertex)):
            continue
        generator = ["I"] * n
        generator[vertex] = "X"
        for neighbor in adjacency[vertex]:
            generator[neighbor] = "Z"
        for index in range(n):
            local_phase, local_pauli = pauli[(term[index], generator[index])]
            phase *= local_phase
            term_list = list(term)
            term_list[index] = local_pauli
            term = tuple(term_list)
    if abs(phase.imag) > 1e-9 or round(phase.real) not in (-1, 1):
        raise RuntimeError("Unexpected non-Hermitian graph stabilizer product")
    return int(round(phase.real)), term


def random_graph_state_settings(n: int,
                                edges: list[tuple[int, int]],
                                k: int,
                                seed: int,
                                shots: int) -> list[dict]:
    if n > 62 or type(k) is not int or k < 2 or type(shots) is not int or shots < 1:
        raise ValueError("Expected n <= 62, at least two draws and positive shots")
    rng = np.random.default_rng(seed)
    prep = graph_state(n, edges)
    prep.barrier()
    settings = []
    for index, mask in enumerate(rng.integers(1 << n, size=k).tolist()):
        sign, term = signed_graph_term(n, edges, mask)
        circuit = pauli_measurement_circuit(prep, term)
        circuit.name = f"graph_draw_{index}"
        settings.append({
            "label": circuit.name,
            "circuit": circuit,
            "shots": shots,
            "info": {"mask": mask, "sign": sign, "pauli": "".join(term),
                     "edges": [list(edge) for edge in edges]},
        })
    return settings


def random_graph_state_score(settings: list[dict],
                             counts: list[dict[str, int]]) -> dict:
    if len(settings) != len(counts) or len(settings) < 2:
        raise ValueError("Check draw count")
    values = []
    for setting, histogram in zip(settings, counts):
        term = tuple(setting["info"]["pauli"])
        clean, size = _normalise_counts(histogram, len(term))
        if size != setting["shots"]:
            raise ValueError("Unexpected random graph-state shot count")
        edges = [tuple(edge) for edge in setting["info"]["edges"]]
        expected_sign, expected_term = signed_graph_term(
            len(term), edges, setting["info"]["mask"])
        if expected_sign != setting["info"]["sign"] or expected_term != term:
            raise ValueError("Unexpected stabilizer metadata")
        values.append(setting["info"]["sign"] * pauli_expectation(clean, term)[0])
    k = len(values)
    return {
        "score": mean(values),
        "se": stdev(values) / sqrt(k),
        "lower": mean(values) - sqrt(2 * log(20) / k),
    }
