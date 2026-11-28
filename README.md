# HHL Quantum Linear Solver

> Reproduction and critical study of the HHL quantum algorithm for solving linear systems,
> based on Zaman, Morrell & Wong, *A Step-by-Step HHL Algorithm Walkthrough to Enhance
> Understanding of Critical Quantum Computing Concepts* (IEEE Access, 2023).

**Status:** work in progress

## Context

This repository accompanies a research-paper study carried out during my Master's degree in
Computer Science (Artificial Intelligence track) at the University of Bordeaux, as part of the
course *Lecture d'article et documentation scientifique* (2026–2027).

The paper explains HHL step by step on a 2×2 system solved with 4 qubits. This project reproduces
that example and asks: **can HHL really solve linear systems exponentially faster than classical
methods, and under which conditions does this promise hold?** The code reproduces the paper's
results, then studies what the toy example leaves out: the effect of noise and the real gate cost
of the circuit.

## Key results

- **The paper's example is reproduced.** On an ideal simulator (8192 shots), the ratio
  P(b=1, a=1) / P(b=0, a=1) is 8.91, against 9 in theory and 8.95 in the paper.
- **Noise destroys the answer quickly.** With a 1% error per CNOT, the ratio falls to 4.9; at 5%,
  to 1.8. The success probability P(a=1) barely changes: post-selection does not filter out noise.
- **The circuit is costly.** It needs 18 CNOTs for a 2×2 system, and 27 once mapped onto the
  connectivity of `ibmq_santiago`, the device used in the paper.
- **Noise models are optimistic.** The stored santiago noise model gives a ratio of 4.8, against
  2.5 measured on the real device in the paper.

![P(b=1 | a=1) versus the two-qubit gate error](results/figures/hhl_noise_sweep.png)

All numbers are in `results/reproduction/results.json`.

## What I did

- [x] Reproduced the paper's 4-qubit HHL example with Qiskit (≥ 1.0, tested with 2.6)
- [ ] Traced the intermediate quantum states and checked them against the paper's equations
- [x] Studied the effect of hardware noise (simple noise model and `ibmq_santiago` noise model)
- [x] Counted the two-qubit gates after transpilation (generic basis and santiago connectivity)
- [x] Added unit tests for the circuit and the analysis
- [ ] Generalised the toy example and discussed its limits
- [ ] Wrote a critical synthesis of the paper (see `report/`, in progress)

## Getting started

```bash
git clone https://github.com/guicausse/hhl-quantum-linear-solver.git
cd hhl-quantum-linear-solver
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

pytest tests/                        # check the circuit and the analysis
python scripts/run_reproduction.py   # run all experiments, save results and figures
```

`scripts/reproduce_paper_example.py` prints the exact final state of the paper's circuit.
`qiskit-ibm-runtime` is only needed for the `ibmq_santiago` noise model; without it, that run is skipped.

## Repository structure

```
├── scripts/          Stand-alone scripts (e.g. one-command reproduction of the paper's example)
├── src/hhl/          Reusable code (the paper's circuit, analysis of the measurements)
├── notebooks/        Step-by-step notebooks (to come)
├── tests/            Unit tests (pytest)
├── results/          Figures used in the report and raw results (JSON)
├── learning/         Learning notes and exercises (Exo7 "Quantum" course, etc.)
├── report/           Synthesis (LaTeX sources)
└── references.bib    Bibliography
```

## References

- A. Zaman, H. J. Morrell, H. Y. Wong. *A Step-by-Step HHL Algorithm Walkthrough to Enhance
  Understanding of Critical Quantum Computing Concepts.* IEEE Access, 2023.
  [arXiv:2108.09004](https://arxiv.org/abs/2108.09004) ·
  [original code](https://github.com/hywong2/HHL_Example)
- A. W. Harrow, A. Hassidim, S. Lloyd. *Quantum algorithm for linear systems of equations.*
  Physical Review Letters 103, 150502 (2009).
- S. Aaronson. *Read the fine print.* Nature Physics 11, 291–293 (2015).

See `references.bib` for the full bibliography.

## Acknowledgements

- Supervision: Pierre Ramet (University of Bordeaux)
- Learning resources: Arnaud Bodin's *Quantum* course (Exo7), John Watrous's
  *Understanding Quantum Information and Computation*
- The simulation code was written with the help of an AI assistant (Claude); I checked the
  results, ran the tests and interpreted the numbers.

## License

The code in this repository is released under the MIT License (see `LICENSE`).
The original paper is not redistributed here; please refer to the links above.
