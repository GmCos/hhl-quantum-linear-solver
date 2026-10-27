# HHL Quantum Linear Solver

> Reproduction and critical study of the HHL quantum algorithm for solving linear systems,
> based on Zaman, Morrell & Wong, *A Step-by-Step HHL Algorithm Walkthrough to Enhance
> Understanding of Critical Quantum Computing Concepts* (IEEE Access, 2023).

**Status:** work in progress

## Context

This repository accompanies a research-paper study carried out during my Master's degree in
Computer Science (Artificial Intelligence track) at the University of Bordeaux, as part of the
course *Lecture d'article et documentation scientifique* (2026–2027).

<!-- TODO: one paragraph on the goal of the project and the research question. -->

## Key results

<!-- TODO: main figure (theory vs. simulator vs. noisy simulator) and the recovered 1:9 ratio. -->

## What I did

- [ ] Reproduced the paper's 4-qubit HHL example with Qiskit 1.x
- [ ] Traced the intermediate quantum states and checked them against the paper's equations
- [ ] Studied the effect of hardware noise
- [ ] Generalised the toy example and discussed its limits
- [ ] Wrote a critical synthesis of the paper (see `report/`)

## Getting started

```bash
git clone https://github.com/guicausse/hhl-quantum-linear-solver.git
cd hhl-quantum-linear-solver
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab
```

## Repository structure

```
├── scripts/          Stand-alone scripts (e.g. one-command reproduction of the paper's example)
├── src/hhl/          Reusable code (circuit construction, analysis, plotting)
├── notebooks/        Step-by-step notebooks, from the basics to the HHL study
├── tests/            Unit tests (pytest)
├── results/figures/  Figures used in the report
├── learning/         Learning notes and exercises (Exo7 "Quantum" course, etc.)
├── report/           Final synthesis (PDF)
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

## License

The code in this repository is released under the MIT License (see `LICENSE`).
The original paper is not redistributed here; please refer to the links above.
