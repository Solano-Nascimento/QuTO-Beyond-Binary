"""Check controlled timing and majority decoding against exact limits."""
import pytest

from src.cluster_tradeoff import groups, layers, sample


@pytest.mark.parametrize("spacing", [2,3,19])
def test_schedule(spacing):
    path = tuple(range(20))
    nodes = dict.fromkeys(path, (0,0,0))
    edges = {(i,i+1): 0 for i in range(19)}
    schedule = layers(20, spacing)
    assert sorted(i for layer in schedule for i in layer) == list(range(19))
    assert all(len({q for i in layer for q in (i,i+1)}) == 2*len(layer) for layer in schedule)
    assert sample(path, nodes, edges, {}, spacing=spacing, shots=512) == (1,0)


def test_three_votes_and_no_postselection():
    path = (0,1)
    p = .1
    nodes = {0:(p,p,0), 1:(0,0,0), 2:(p,p,0), 3:(p,p,0)}
    edges = {(0,1):0, (0,2):0, (0,3):0}
    triples = groups(path, nodes, edges)
    assert triples == [(0,2,3)]
    before, _ = sample(path, nodes, edges, {})
    after, _ = sample(path, nodes, edges, {}, copies=triples)
    assert before == pytest.approx(1-2*p, abs=.01)
    assert after == pytest.approx(1-2*(3*p*p-2*p**3), abs=.01)
