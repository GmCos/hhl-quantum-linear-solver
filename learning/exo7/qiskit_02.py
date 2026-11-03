import numpy as np
import matplotlib.pyplot as plt

from qiskit import QuantumCircuit, transpile               # build and adapt circuits
from qiskit.quantum_info import Statevector, Operator      # exact state, gate matrix
from qiskit.circuit.library import QFT, Initialize         # ready-made circuits (QFT, Initialize...)
from qiskit.visualization import plot_histogram            # bar charts
from qiskit_aer import AerSimulator                        # fast / noisy simulation


simulator = AerSimulator()

circuit = QuantumCircuit(1)

alpha0 = 3+1j
beta0 = 1-2j
norme = np.sqrt(abs(alpha0)**2 + abs(beta0)**2)
alpha, beta = alpha0/norme, beta0/norme
initial_state = [alpha, beta]
initial_qubit = Initialize(initial_state)
circuit.append(initial_qubit, [0])
print(Statevector(circuit))

circuit.x(0)

print(circuit.draw(output='text'))

compiled = transpile(circuit, simulator)
job = simulator.run(compiled)

result = job.result()

coefficients = Statevector(circuit)
print("Coefficient alpha:", coefficients[0])
print("Coefficient beta:", coefficients[1])