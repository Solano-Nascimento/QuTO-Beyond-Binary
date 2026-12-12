"""Offline sensitivity study for a fixed 20-site linear cluster. No IQM calls."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import numpy as np

from src.cluster_emerald import choose, profile


def groups(path, nodes, edges):
    """Disjoint direct fanouts. Maximize coverage, then favor low gate costs."""
    triples = [(q, a, b) for q in path for a, b in combinations(
        [v for v in nodes if (q, v) in edges and v not in path], 2)]
    def merit(group):
        q, a, b = group
        return sum(nodes[q][:2])/2 - sum(edges[q, v] + 2*nodes[v][2] for v in (a, b))
    # Exact for the small candidate set on the archived path.
    if len(triples) > 18:
        raise ValueError("Too many triples for exhaustive search")
    for size in range(len(triples), -1, -1):
        possible = [s for s in combinations(triples, size) if len(set(sum(s, ()))) == 3*size]
        if possible:
            best = max(possible, key=lambda s: sum(map(merit, s)))
            return sorted(best, key=merit, reverse=True)


def layers(n, spacing):
    """Distance between left endpoints of CZs in one time slot."""
    if n < 2 or not 2 <= spacing <= max(n-1, 2):
        raise ValueError("Invalid layer spacing")
    return [list(range(start, n-1, spacing)) for start in range(min(spacing, n-1))]


def sample(path, nodes, edges, t2, *, spacing=2, cross=0., idle=0., copies=(),
           shots=32768, seed=42, readout=True, t1=None, copy_slot=0.):
    """Sample error frames for H, CZ and X/Z readout, q0 first.

    idle is seconds of phase decay per idle CZ slot. cross is the probability
    of a correlated Z pair at adjacent boundaries of simultaneous CZ gates.
    """
    rng = np.random.default_rng(seed)
    n = len(path)
    schedule = layers(n, spacing)
    rates = np.array([nodes[q][2] for q in path])[:, None]

    def flip(p):
        return rng.random(shots) < p

    def observe(q, bits):
        a, b, _ = nodes[q]
        return bits ^ flip(np.where(bits, b, a)) if readout else bits

    def wait(q, value, slots):
        if not copy_slot:
            return value
        return value & ~flip(1-np.exp(-slots*copy_slot/t1[q]))

    passes = []
    for color in (0, 1):
        # A depolarizing replacement after H can be represented by a Z flip on |+>.
        x = np.zeros((n, shots), dtype=bool)
        z = rng.random(x.shape) < rates
        for layer in schedule:
            active = set()
            for i in layer:
                active.update((i, i+1))
                z[i] ^= x[i+1]
                z[i+1] ^= x[i]
                fault = flip(4*edges[path[i], path[i+1]]/3)
                for component in (x[i], z[i], x[i+1], z[i+1]):
                    component ^= fault & flip(.5)
            if idle:
                for i in range(n):
                    if i not in active:
                        z[i] ^= flip((1-np.exp(-idle/t2[path[i]]))/2)
            if cross:
                for i in layer:
                    if i+2 in layer:
                        pair = flip(cross)
                        z[i+1] ^= pair
                        z[i+2] ^= pair

        # In a color setting the Z bits are free and the X bits are fixed by their neighbors.
        bits = rng.random(x.shape) < .5
        for i in range(color, n, 2):
            bits[i] = False
            if i:
                bits[i] ^= bits[i-1]
            if i+1 < n:
                bits[i] ^= bits[i+1]
        bits ^= x
        bits[color::2] ^= x[color::2] ^ z[color::2]
        bits[color::2] ^= rng.random(bits[color::2].shape) < rates[color::2]
        observed = np.array([observe(q, wait(q, bits[i], 2) if copies else bits[i])
                             for i, q in enumerate(path)])
        for q, a, b in copies:
            i = path.index(q)
            data = bits[i].copy()
            votes = []
            for v in (a, b):
                # H-CZ-H on the target. A control flip after CZ affects the next copy.
                copy = data ^ flip(nodes[v][2])
                fault = flip(4*edges[q, v]/3)
                data ^= fault & flip(.5)
                copy ^= (fault & flip(.5)) ^ flip(nodes[v][2])
                data = wait(q, data, 1)
                votes.append(observe(v, wait(v, copy, 1) if v == a else copy))
            first, second = votes
            observed[i] = (first & second) | (observe(q, data) & (first | second))

        parity = observed.copy()
        parity[1:] ^= observed[:-1]
        parity[:-1] ^= observed[1:]
        passes.append(float((~parity[color::2].any(axis=0)).mean()))
    return sum(passes)-1, sum(p*(1-p)/shots for p in passes)**.5


def main(snapshot):
    _, nodes, edges = profile(snapshot)
    path = choose(nodes, edges, 20)
    observations = json.loads(Path(snapshot).read_text(encoding="utf-8"))["observations"]
    def times(suffix):
        return {o["dut_field"].split(".")[2]: o["value"] for o in observations
                if o["dut_field"].endswith(suffix) and not o["invalid"] and o["unit"] == "s"}
    t1, t2 = times(".t1_time"), times(".t2_time")
    triples = groups(path, nodes, edges)
    print("Selected fanouts", triples)
    print("spacing,phase_ns,cross,protected,copy_slot_ns,score,sampling_se")
    for spacing, duration, cross, protected in [
        (2, 0, 0, 0), (2, 40, 0, 0), (3, 40, 0, 0), (19, 40, 0, 0),
        (2, 40, .005, 0), (3, 40, .005, 0), (2, 40, .01, 0),
        (2, 40, 0, 2), (2, 40, 0, 4), (2, 40, 0, len(triples))]:
        for slot in ((0, 80, 200) if protected else (0,)):
            score, se = sample(path, nodes, edges, t2, spacing=spacing, idle=duration*1e-9,
                               cross=cross, copies=triples[:protected], t1=t1, copy_slot=slot*1e-9)
            print(spacing, duration, cross, protected, slot, round(score, 5), round(se, 5), sep=",")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot")
    main(parser.parse_args().snapshot)
