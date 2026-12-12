"""Figures for local GHZ topology and noise studies."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from src.ghz_noise import ideal_readout_only_witness
from src.ghz_witness import GME_THRESHOLD

TOPOLOGIES = ("star", "chain", "tree")
COLORS = {"star": "tab:blue", "chain": "tab:orange", "tree": "tab:green"}


def plot_circuit_performance(results: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Show logical depth, connectivity demand, and measured Aer wall time."""
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(1, 3, figsize=(14, 4), constrained_layout=True)
    metrics = (
        ("state_depth", "Logical state depth"),
        ("maximum_logical_degree", "Maximum logical degree"),
        ("simulation_seconds", "Aer simulation time (s)"),
    )
    for axis, (key, title) in zip(axes, metrics, strict=True):
        for topology in TOPOLOGIES:
            rows = sorted((row for row in results if row["topology"] == topology),
                          key=lambda row: row["n_qubits"])
            axis.plot([row["n_qubits"] for row in rows], [row[key] for row in rows],
                      marker="o", color=COLORS[topology], label=topology)
        axis.set(xlabel="Qubits", ylabel=title, title=title)
        axis.grid(alpha=0.25)
    axes[0].legend()
    figure.suptitle("GHZ circuit performance | logical circuits and local stabilizer Aer")
    figure.savefig(path, dpi=170)
    plt.close(figure)


def plot_gate_noise_sensitivity(results: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Show sampled witness degradation under two-qubit depolarizing noise."""
    import matplotlib.pyplot as plt

    sizes = sorted({row["n_qubits"] for row in results})
    figure, axes = plt.subplots(2, 3, figsize=(13, 7), constrained_layout=True,
                                sharex=True, sharey=True)
    for axis, n_qubits in zip(axes.flat, sizes):
        axis.axhline(GME_THRESHOLD, color="black", linestyle="--", linewidth=1)
        for topology in TOPOLOGIES:
            rows = sorted((row for row in results if row["n_qubits"] == n_qubits
                           and row["topology"] == topology),
                          key=lambda row: row["noise"]["two_qubit_depolarizing"])
            axis.errorbar(
                [100 * row["noise"]["two_qubit_depolarizing"] for row in rows],
                [row["fidelity_lower_bound"] for row in rows],
                yerr=[row["binomial_standard_error"] for row in rows],
                marker="o", capsize=2, color=COLORS[topology], label=topology,
            )
        axis.set(title=f"{n_qubits} qubits", xlabel="CX depolarizing parameter (%)",
                 ylabel="Estimated fidelity lower bound", ylim=(-0.1, 1.05))
        axis.grid(alpha=0.2)
    for unused_axis in list(axes.flat)[len(sizes):]:
        unused_axis.set_visible(False)
    axes.flat[0].legend()
    figure.suptitle("Local stabilizer simulation | one standard error bars | per-point threshold")
    figure.savefig(path, dpi=170)
    plt.close(figure)


def plot_readout_noise_sensitivity(results: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Compare sampled readout-only witness values with the exact formula."""
    import matplotlib.pyplot as plt
    import numpy as np

    sizes = sorted({row["n_qubits"] for row in results})
    maximum = max(row["noise"]["readout_0_to_1"] for row in results)
    grid = np.linspace(0, maximum, 160)
    minimum_y = min(
        -0.1,
        min(row["fidelity_lower_bound"] for row in results),
        min(ideal_readout_only_witness(n_qubits, maximum) for n_qubits in sizes),
    ) - 0.05
    figure, axis = plt.subplots(figsize=(9, 5), constrained_layout=True)
    colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(sizes)))
    for color, n_qubits in zip(colors, sizes, strict=True):
        rows = sorted((row for row in results if row["n_qubits"] == n_qubits),
                      key=lambda row: row["noise"]["readout_0_to_1"])
        axis.plot(100 * grid, [ideal_readout_only_witness(n_qubits, r) for r in grid],
                  color=color, label=f"{n_qubits} qubits: exact")
        axis.errorbar(
            [100 * row["noise"]["readout_0_to_1"] for row in rows],
            [row["fidelity_lower_bound"] for row in rows],
            yerr=[row["binomial_standard_error"] for row in rows],
            fmt="o", capsize=2, color=color,
        )
    axis.axhline(GME_THRESHOLD, color="black", linestyle="--", label="GME threshold")
    axis.set(xlabel="Symmetric readout flip (%)", ylabel="Fidelity lower bound",
             title="Readout-only noise | lines exact, markers sampled", ylim=(minimum_y, 1.05))
    axis.legend(ncol=2)
    axis.grid(alpha=0.2)
    figure.savefig(path, dpi=170)
    plt.close(figure)


def plot_combined_certification(results: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Compare point estimates and per-point one-sided bounds under both errors."""
    import matplotlib.pyplot as plt

    figure, axis = plt.subplots(figsize=(9, 5), constrained_layout=True)
    for topology in TOPOLOGIES:
        rows = sorted((row for row in results if row["topology"] == topology),
                      key=lambda row: row["n_qubits"])
        x = [row["n_qubits"] for row in rows]
        axis.plot(x, [row["fidelity_lower_bound"] for row in rows], marker="o",
                  color=COLORS[topology], label=f"{topology}: estimate")
        axis.plot(x, [row["one_sided_confidence_lower_bound"] for row in rows],
                  linestyle=":", marker=".", color=COLORS[topology],
                  label=f"{topology}: 95% lower")
    axis.axhline(GME_THRESHOLD, color="black", linestyle="--", label="GME threshold")
    axis.set(xlabel="Qubits", ylabel="Fidelity lower bound",
             title="Combined CX and readout noise | local stabilizer simulation",
             ylim=(-0.1, 1.05))
    axis.legend(ncol=2)
    axis.grid(alpha=0.2)
    figure.savefig(path, dpi=170)
    plt.close(figure)


def plot_offline_iqm_routing(profiles: Sequence[dict[str, Any]], path: str | Path) -> None:
    """Show routing cost on representative local IQM fake backends."""
    import matplotlib.pyplot as plt
    import numpy as np

    sizes = [report["n_qubits"] for report in profiles]
    x = np.arange(len(sizes))
    width = 0.25
    figure, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for axis, (key, title) in zip(
        axes,
        (("depth", "Transpiled Z depth"), ("two_qubit_gate_count", "Transpiled two-qubit gates")),
        strict=True,
    ):
        for offset, topology in enumerate(TOPOLOGIES):
            values = [report["profiles"][topology]["Z"][key] for report in profiles]
            axis.bar(x + (offset - 1) * width, values, width,
                     label=topology, color=COLORS[topology])
        axis.set_xticks(x, [str(size) for size in sizes])
        axis.set(xlabel="GHZ qubits", ylabel=title, title=title)
    axes[0].legend()
    figure.suptitle("Offline IQM fake-backend routing | no Resonance hardware data")
    figure.savefig(path, dpi=170)
    plt.close(figure)
