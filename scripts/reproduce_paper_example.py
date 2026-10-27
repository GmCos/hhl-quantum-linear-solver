"""
Reproduction de l'exemple numérique de l'article :
  Zaman, Morrell & Wong, "A Step-by-Step HHL Algorithm Walkthrough to Enhance
  Understanding of Critical Quantum Computing Concepts", IEEE Access 2023
  (arXiv:2108.09004), Section III et Figure 3.

Système résolu :  A x = b  avec  A = [[1, -1/3], [-1/3, 1]]  et  b = (0, 1)
Solution exacte : x = (3/8, 9/8)  ->  rapport |x0|^2 : |x1|^2 = 1 : 9

Écrit pour Qiskit >= 1.0 (aucun simulateur externe nécessaire).
Installation :  pip install qiskit
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

# --- Registres (convention little-endian de l'article et de Qiskit) ---------
# q0 = ancilla (LSB), q1 = c0, q2 = c1 (registre "horloge"), q3 = b (MSB)
a, c0, c1, b = 0, 1, 2, 3
qc = QuantumCircuit(4)

# --- 1. Préparation de l'état : |b> = |1>  (Eq. 50) -------------------------
qc.x(b)
qc.barrier()

# --- 2. Estimation de phase (QPE) --------------------------------------------
# Superposition des qubits horloge (Eq. 51)
qc.h([c0, c1])
# Contrôlées U = exp(iAt) et U^2, avec t = 3π/4.
# Paramètres de la porte U à 4 paramètres (θ, φ, λ, γ) donnés dans l'article (Eq. 38) :
qc.cu(np.pi / 2, -np.pi / 2, np.pi / 2, 3 * np.pi / 4, c0, b)   # U    contrôlée par c0
qc.cu(np.pi, np.pi, 0, 0, c1, b)                                  # U^2  contrôlée par c1
# QFT inverse sur le registre horloge (Eq. 55-59).
# Matrice de l'article : IQFT|k> = 1/2 * sum_j i^(-jk) |j>, avec k = 2*c1 + c0
IQFT = np.array([[1j ** (-j * k) for k in range(4)] for j in range(4)]) / 2
qc.append(UnitaryGate(IQFT, label="IQFT"), [c0, c1])
qc.barrier()

# --- 3. Rotation de l'ancilla : amplitude ∝ 1/λ (Eq. 45-48) -----------------
qc.cry(np.pi / 3, c1, a)   # valeur propre encodée |10> -> θ = 2·arcsin(1/2) = π/3
qc.cry(np.pi, c0, a)       # valeur propre encodée |01> -> θ = 2·arcsin(1/1) = π
qc.barrier()

# --- 4. Décalcul : QPE inverse (Eq. 24-27) -----------------------------------
qc.append(UnitaryGate(IQFT.conj().T, label="QFT"), [c0, c1])
qc.cu(np.pi, np.pi, 0, 0, c1, b)                                  # (U^2)^-1 = U^2 ici
qc.cu(np.pi / 2, np.pi / 2, -np.pi / 2, -3 * np.pi / 4, c0, b)   # U^-1
qc.h([c0, c1])

print(qc.draw())

# --- 5. Résultat -------------------------------------------------------------
psi = Statevector(qc)
print("\nAmplitudes non nulles (ordre des bits : b c1 c0 a) :")
for bits, amp in psi.to_dict().items():
    if abs(amp) > 1e-9:
        print(f"  |{bits}>  {amp.real:+.4f}")

probs = psi.probabilities_dict()
p0 = probs.get("0001", 0)   # b = 0, horloge = 00, ancilla = 1
p1 = probs.get("1001", 0)   # b = 1, horloge = 00, ancilla = 1
print(f"\nProbabilités jointes P(b=0, a=1) : P(b=1, a=1) = {p0:.4f} : {p1:.4f}  ->  1 : {p1 / p0:.2f}")
print(f"Probabilités conditionnelles sachant a=1 : P(b=0) = {p0 / (p0 + p1):.2f}, P(b=1) = {p1 / (p0 + p1):.2f}")
print(f"Probabilité de succès P(a=1) = {sum(v for k, v in probs.items() if k.endswith('1')):.3f}  (attendu : 5/8 = 0.625)")
print("Attendu (solution exacte) : 1 : 9")

# --- 6. (Optionnel) Simulation avec mesures, comme la Figure 4 ---------------
# from qiskit.primitives import StatevectorSampler
# qm = qc.copy(); qm.measure_all()
# counts = StatevectorSampler().run([qm], shots=8192).result()[0].data.meas.get_counts()
# print(counts)
