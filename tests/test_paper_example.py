"""Checks of the paper's 2x2 example (run with: pytest tests/)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hhl.analysis import summarise
from hhl.paper_example import THEORY, build_paper_circuit


def test_exact_state_matches_theory():
    from qiskit.quantum_info import Statevector

    probs = Statevector(build_paper_circuit()).probabilities_dict()
    result = summarise(probs)
    assert result["p_b0_a1"] == pytest.approx(THEORY["p_b0_a1"], abs=1e-9)
    assert result["p_b1_a1"] == pytest.approx(THEORY["p_b1_a1"], abs=1e-9)
    assert result["p_success"] == pytest.approx(THEORY["p_success"], abs=1e-9)
    assert result["ratio"] == pytest.approx(9.0)


def test_clock_is_uncomputed():
    from qiskit.quantum_info import Statevector

    probs = Statevector(build_paper_circuit()).probabilities_dict()
    # bitstrings read "b c1 c0 a": after uncomputation the clock (middle bits) is 00
    assert all(k[1:3] == "00" for k, v in probs.items() if v > 1e-12)


def test_summarise_reads_bit_order():
    counts = {"0001": 10, "1001": 90, "1000": 60, "0000": 40}
    result = summarise(counts)
    assert result["p_b0_a1"] == pytest.approx(0.05)
    assert result["p_b1_a1"] == pytest.approx(0.45)
    assert result["p_success"] == pytest.approx(0.5)
    assert result["p_b1_given_a1"] == pytest.approx(0.9)
