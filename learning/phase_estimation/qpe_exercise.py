"""
Exercise: quantum phase estimation (QPE) with 3 clock qubits.

Goal
----
U has an eigenvector |psi> with U|psi> = exp(2*pi*i*phi) |psi>.
We want to read phi in binary on 3 clock qubits.

    Part 1: U = T gate, eigenvector |1>, phi = 1/8  -> expected: '001' with probability 1
    Part 2: same circuit with phi = 1/3              -> expected: spread around '011'

Qubit layout
------------
    q0, q1, q2 : clock register (q0 is the least significant bit)
    q3         : target register, prepared in the eigenvector |1>

Note on Qiskit's bit order: results are printed as 'c2 c1 c0',
i.e. q2 on the LEFT and q0 on the RIGHT. So '001' means q0 = 1.
"""

from math import pi

import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator

N_CLOCK = 3          # number of clock qubits
TARGET = N_CLOCK     # index of the target qubit (q3)


def inverse_qft(n: int) -> QuantumCircuit:
    """Inverse quantum Fourier transform on n qubits (given, nothing to do here).

    It "peels" the binary digits of the phase one by one: each controlled
    phase with a negative angle removes the contribution of a digit that
    has already been read, then a Hadamard reads the next one.
    """
    qc = QuantumCircuit(n, name="QFT†")
    # Reverse the qubit order (the QFT outputs the digits in reverse order)
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    for j in range(n):
        for k in range(j):
            qc.cp(-pi / 2 ** (j - k), k, j)
        qc.h(j)
    return qc


def build_qpe(phi: float) -> QuantumCircuit:
    """Build the QPE circuit for U = phase gate with phase phi (in turns).

    For phi = 1/8, U is exactly the T gate.
    U^(2^j) multiplies |1> by exp(2*pi*i * 2^j * phi): a phase of
    2*pi * 2^j * phi radians.
    """
    qc = QuantumCircuit(N_CLOCK + 1, N_CLOCK)

    # --- Step 0: prepare the target in the eigenvector |1> --------------
    # TODO: one gate on qubit TARGET
    #       hint: which gate turns |0> into |1>?

    qc.x(TARGET)

    # --- Step 1: put every clock qubit in |+> ---------------------------

    for j in range(N_CLOCK):
        qc.h(j)

    qc.barrier()

    # --- Step 2: controlled U^(2^j), clock qubit j as control ----------

    for j in range(N_CLOCK):
        angle = 2 * pi * (2**j) * phi
        qc.cp(angle, j, TARGET)

    qc.barrier()

    # --- Step 3: inverse QFT on the clock register (given) -------------
    qc.compose(inverse_qft(N_CLOCK), qubits=range(N_CLOCK), inplace=True)

    # --- Step 4: measure the clock register -----------------------------

    for j in range(N_CLOCK):
        qc.measure(j, j)

    return qc


def run(phi: float, shots: int = 2000) -> dict:
    """Simulate the circuit and return the measurement counts."""
    qc = build_qpe(phi)
    print(qc.draw())
    simulator = AerSimulator()
    counts = simulator.run(transpile(qc, simulator), shots=shots).result().get_counts()
    return counts


if __name__ == "__main__":
    # Part 1: T gate
    phi = 1 / 8
    counts = run(phi)
    print(f"phi = {phi}: {counts}")
    best = max(counts, key=counts.get)
    print(f"Most frequent result: {best} -> estimated phi = {int(best, 2)}/{2 ** N_CLOCK}")
    plot_histogram(counts, title=f"QPE, phi = {phi:.3f}")
    plt.show()

    # Part 2: uncomment once Part 1 works
    phi = 1 / 3
    counts = run(phi)
    print(f"phi = {phi}: {counts}")
    best = max(counts, key=counts.get)
    print(f"Most frequent result: {best} -> estimated phi = {int(best, 2)}/{2 ** N_CLOCK}")
    plot_histogram(counts, title=f"QPE, phi = {phi:.3f}")
    plt.show()
