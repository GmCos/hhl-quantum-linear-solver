"""Section 4 experiments: reproduce the paper's 2x2 HHL example with shots and noise.

Runs, for the paper's circuit (src/hhl/paper_example.py):
  1. an ideal shot-based simulation (8192 shots, as in the paper's hardware run; its simulator run used 65536);
  2. a sweep over a simple depolarizing + readout noise model;
  3. optionally, a simulation of ibmq_santiago from its stored noise data
     (only if qiskit-ibm-runtime is installed: pip install qiskit-ibm-runtime);
and counts the two-qubit gates after transpilation.

Outputs:
  results/reproduction/results.json
  results/figures/hhl_outcomes.png      joint probabilities P(b, a=1) per run
  results/figures/hhl_noise_sweep.png   P(b=1 | a=1) versus the two-qubit error rate

Usage (from the repository root):  python scripts/run_reproduction.py
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from hhl.analysis import complete, summarise, two_qubit_gate_count
from hhl.paper_example import PAPER_RESULTS, THEORY, build_paper_circuit

SHOTS = 8192
SEED = 2026
BASIS = ["cx", "rz", "sx", "x"]
NOISE_LEVELS = [0.0, 0.002, 0.005, 0.01, 0.02, 0.05]
NOISE_FOR_FIGURE = 0.01

FIG_DIR = ROOT / "results" / "figures"
OUT_DIR = ROOT / "results" / "reproduction"


def simple_noise_model(p2: float) -> NoiseModel:
    """Depolarizing error p2 on CX, p2/10 on single-qubit gates, readout error p2.

    Illustrative only: these are not calibrated hardware values.
    """
    model = NoiseModel()
    if p2 == 0:
        return model
    model.add_all_qubit_quantum_error(depolarizing_error(p2 / 10, 1), ["sx", "x"])
    model.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ["cx"])
    model.add_all_qubit_readout_error(ReadoutError([[1 - p2, p2], [p2, 1 - p2]]))
    return model


def run_counts(simulator, circuit) -> dict:
    return simulator.run(circuit, shots=SHOTS).result().get_counts()


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    circuit = build_paper_circuit(measure=True)
    transpiled = transpile(circuit, basis_gates=BASIS, optimization_level=1, seed_transpiler=SEED)
    runs = {"Theory": complete(THEORY)}
    gate_counts = {"generic basis": {"two_qubit_gates": two_qubit_gate_count(transpiled),
                                     "depth": transpiled.depth()}}

    # 1. Ideal simulation with shots
    ideal = AerSimulator(seed_simulator=SEED)
    runs["My simulation - ideal"] = summarise(run_counts(ideal, transpiled))

    # 2. Noise sweep
    sweep = []
    for p2 in NOISE_LEVELS:
        noisy = AerSimulator(noise_model=simple_noise_model(p2), seed_simulator=SEED)
        result = summarise(run_counts(noisy, transpiled))
        sweep.append({"p2": p2, **result})
        if p2 == NOISE_FOR_FIGURE:
            runs[f"My simulation - noise p2 = {p2:.0%}"] = result

    # 3. Ibmq_santiago from stored noise data
    try:
        from qiskit_ibm_runtime.fake_provider import FakeSantiagoV2

        backend = FakeSantiagoV2()
        on_device = transpile(circuit, backend=backend, optimization_level=1, seed_transpiler=SEED)
        santiago = AerSimulator.from_backend(backend, seed_simulator=SEED)
        runs["My simulation - santiago noise model"] = summarise(run_counts(santiago, on_device))
        gate_counts["ibmq_santiago layout"] = {"two_qubit_gates": two_qubit_gate_count(on_device),
                                               "depth": on_device.depth()}
    except Exception as error:
        print(f"[skip] santiago noise model unavailable: {error}")

    for name, values in PAPER_RESULTS.items():
        runs[name] = complete(values)

    # --- Text summary ---------------------------------------------------------
    print(f"\n{'Run':<40} {'P(b=0,a=1)':>11} {'P(b=1,a=1)':>11} {'ratio':>7} {'P(b=1|a=1)':>11} {'P(a=1)':>7}")
    for name, r in runs.items():
        print(f"{name:<40} {r['p_b0_a1']:>11.4f} {r['p_b1_a1']:>11.4f} {r['ratio']:>7.2f}"
              f" {r['p_b1_given_a1']:>11.3f} {r['p_success']:>7.3f}")
    print("\nNoise sweep (two-qubit error p2):")
    for s in sweep:
        print(f"  p2 = {s['p2']:<6} P(b=1|a=1) = {s['p_b1_given_a1']:.3f}  ratio = {s['ratio']:.2f}"
              f"  P(a=1) = {s['p_success']:.3f}")
    print("\nTwo-qubit gates after transpilation:")
    for layout, c in gate_counts.items():
        print(f"  {layout}: {c['two_qubit_gates']} two-qubit gates, depth {c['depth']}")

    (OUT_DIR / "results.json").write_text(json.dumps(
        {"shots": SHOTS, "seed": SEED, "runs": runs, "noise_sweep": sweep, "gate_counts": gate_counts},
        indent=2))

    plot_outcomes(runs)
    plot_noise_sweep(sweep)
    print(f"\nSaved: {OUT_DIR / 'results.json'}, {FIG_DIR / 'hhl_outcomes.png'}, {FIG_DIR / 'hhl_noise_sweep.png'}")


# --- Figures ------------------------------------------------------------------
SHORT_LABELS = {
    "Theory": "Theory",
    "My simulation - ideal": "Mine\nideal",
    f"My simulation - noise p2 = {NOISE_FOR_FIGURE:.0%}": f"Mine\nnoise {NOISE_FOR_FIGURE:.0%}",
    "My simulation - santiago noise model": "Mine\nsantiago model",
    "Paper - IBM simulator (Fig. 4)": "Paper\nsimulator",
    "Paper - ibmq_santiago (Fig. 5)": "Paper\nibmq_santiago",
}
BLUE, ORANGE, GREY, TEXT = "#257de0", "#f47230", "#9c9c9c", "#333333"


def _style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(GREY)
    ax.spines["bottom"].set_color(GREY)
    ax.tick_params(colors=TEXT, labelsize=8)
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)


def plot_outcomes(runs: dict) -> None:
    names = list(runs)
    x = np.arange(len(names))
    width = 0.36
    fig, ax = plt.subplots(figsize=(7, 2.6))
    ax.bar(x - width / 2 - 0.01, [runs[n]["p_b0_a1"] for n in names], width, color=BLUE,
           label=r"$P(b=0,\ a=1)$", edgecolor="white", linewidth=1)
    ax.bar(x + width / 2 + 0.01, [runs[n]["p_b1_a1"] for n in names], width, color=ORANGE,
           label=r"$P(b=1,\ a=1)$", edgecolor="white", linewidth=1)
    ax.set_xticks(x, [SHORT_LABELS.get(n, n) for n in names], fontsize=7)
    ax.set_ylabel("Probability", fontsize=8, color=TEXT)
    ax.set_ylim(0, 0.65)
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper right")
    _style(ax)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "hhl_outcomes.png", dpi=300)
    plt.close(fig)


def plot_noise_sweep(sweep: list) -> None:
    p2 = [100 * s["p2"] for s in sweep]
    cond = [s["p_b1_given_a1"] for s in sweep]
    santiago = complete(PAPER_RESULTS["Paper - ibmq_santiago (Fig. 5)"])["p_b1_given_a1"]
    fig, ax = plt.subplots(figsize=(4.2, 2.6))
    ax.plot(p2, cond, color=BLUE, linewidth=2, marker="o", markersize=5,
            markeredgecolor="white", label="My noisy simulation")
    ax.axhline(0.9, color=TEXT, linewidth=1, linestyle="--")
    ax.axhline(santiago, color=ORANGE, linewidth=1, linestyle=":")
    ax.axhline(0.5, color=GREY, linewidth=1, linestyle="-.")
    ax.text(p2[-1], 0.9, "theory 0.9", fontsize=7, color=TEXT, ha="right", va="bottom")
    # Label on the left, where the curve is well above the line
    ax.text(p2[0], santiago, f"paper, ibmq_santiago {santiago:.2f}", fontsize=7, color=TEXT,
            ha="left", va="bottom")
    ax.text(p2[-1], 0.5, "no information 0.5", fontsize=7, color=TEXT, ha="right", va="bottom")
    ax.set_xlabel("Two-qubit gate error (%)", fontsize=8, color=TEXT)
    ax.set_ylabel(r"$P(b=1 \mid a=1)$", fontsize=8, color=TEXT)
    ax.set_ylim(0.45, 0.95)
    _style(ax)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "hhl_noise_sweep.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    main()
