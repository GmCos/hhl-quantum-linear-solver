import qiskit as q
from qiskit import QuantumCircuit, transpile
import matplotlib.pyplot as plt

from qiskit_aer import AerSimulator

simulator = AerSimulator()

circuit = QuantumCircuit(2, 2)

circuit.h(0)
circuit.x(1)
circuit.cx(0, 1)
circuit.h(1)
circuit.measure([0,1], [0,1])

img_circuit = circuit.draw(output='mpl')
img_circuit.show()

compiled = transpile(circuit, simulator)
job = simulator.run(compiled, shots=1000)

result = job.result()

counts = result.get_counts()
print("Number of '00', '01', '10', '11':", counts)

q.visualization.plot_histogram(counts)
plt.show()