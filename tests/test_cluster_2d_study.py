"""Offline tests for 2D Garnet layout search."""

from src.cluster_2d_study import candidate_layouts
from src.graph_state import bipartition, grid_edges


def test_grid_layout_search_returns_only_complete_embeddings():
    layouts = candidate_layouts(3, 3, limit=5)
    assert layouts
    for row in layouts:
        assert len(row.layout) == 9
        assert len(set(row.layout)) == 9
        assert row.edge_agreement_min > 0
        logical = {physical: i for i, physical in enumerate(row.layout)}
        edges = [(logical[pa], logical[pb]) for pa, pb in
                 ((row.layout[a], row.layout[b]) for a, b in grid_edges(3, 3))]
        even, odd = bipartition(9, edges)
        assert even and odd


def test_grid_layout_search_supports_2_by_5():
    layouts = candidate_layouts(2, 5, limit=5)
    assert layouts
    assert all(len(row.layout) == 10 for row in layouts)
