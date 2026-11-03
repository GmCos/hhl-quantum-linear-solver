import qiskit as q
from qiskit import transpile
from qiskit_aer import AerSimulator
import matplotlib.pyplot as plt


### Part A: Setup

# Simulate a quantum computer
simulator = AerSimulator()


### Part B: Building the circuit

# Quantum circuit with one qubit and one classical bit for the measurement
circuit = q.QuantumCircuit(1, 1)

# A Hadamard gate
circuit.h(0)

# Measure the qubit (gives a classical bit)
circuit.measure(0, 0)

# Display the circuit
print(circuit.draw(output='text'))


### Part C: Execution

# Adapt the circuit to the simulator
compiled = transpile(circuit, simulator)

# Run 1000 shots
job = simulator.run(compiled, shots=1000)


### Part D: Results and visualization

result = job.result()

# Count the outcomes
counts = result.get_counts()
print("Number of '0' and '1':", counts)

# Bar chart
q.visualization.plot_histogram(counts)
plt.show()
