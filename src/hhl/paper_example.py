"""The 2x2 example of Zaman, Morrell & Wong (IEEE Access, 2023), Section III.

System:   A x = b,  A = [[1, -1/3], [-1/3, 1]],  b = (0, 1)
Solution: x = (3/8, 9/8), so |x0|^2 : |x1|^2 = 1 : 9.

Qubit layout (little-endian, as in the paper and in Qiskit):
    q0 = ancilla (least significant), q1 = c0, q2 = c1 (clock), q3 = b (most significant)
A measured bitstring therefore reads "b c1 c0 a".
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate

ANCILLA, C0, C1, B = 0, 1, 2, 3

# Matrix of the paper's 2-qubit inverse QFT: IQFT|k> = 1/2 sum_j i^(-jk) |j>,
# with k = 2*c1 + c0 (c0 is the first qubit passed to the gate, hence the LSB).
IQFT = np.array([[1j ** (-j * k) for k in range(4)] for j in range(4)]) / 2

# Reference values
THEORY = {"p_b0_a1": 0.0625, "p_b1_a1": 0.5625, "p_success": 0.625}
PAPER_RESULTS = {
    "Paper - IBM simulator (Fig. 4)": {"p_b0_a1": 0.063, "p_b1_a1": 0.564, "p_success": 0.627},
    "Paper - ibmq_santiago (Fig. 5)": {"p_b0_a1": 0.1422, "p_b1_a1": 0.3612, "p_success": 0.503},
}


def build_paper_circuit(measure: bool = False) -> QuantumCircuit:
    """Return the 4-qubit HHL circuit of the paper (same gates as scripts/reproduce_paper_example.py)."""
    qc = QuantumCircuit(4, name="HHL 2x2")

    # 1. State preparation
    qc.x(B)
    qc.barrier()

    # 2. Phase estimation with U = exp(iAt), t = 3*pi/4
    qc.h([C0, C1])
    qc.cu(np.pi / 2, -np.pi / 2, np.pi / 2, 3 * np.pi / 4, C0, B)
    qc.cu(np.pi, np.pi, 0, 0, C1, B)
    qc.append(UnitaryGate(IQFT, label="IQFT"), [C0, C1])
    qc.barrier()

    # 3. Controlled rotations
    qc.cry(np.pi / 3, C1, ANCILLA)
    qc.cry(np.pi, C0, ANCILLA)
    qc.barrier()

    # 4. Uncomputation: inverse phase estimation
    qc.append(UnitaryGate(IQFT.conj().T, label="QFT"), [C0, C1])
    qc.cu(np.pi, np.pi, 0, 0, C1, B)
    qc.cu(np.pi / 2, np.pi / 2, -np.pi / 2, -3 * np.pi / 4, C0, B)
    qc.h([C0, C1])

    if measure:
        qc.measure_all()
    return qc
