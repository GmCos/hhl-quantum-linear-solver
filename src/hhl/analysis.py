"""Turn measurement results of the 4-qubit HHL circuit into the quantities of the paper."""


def summarise(distribution: dict) -> dict:
    """Summarise counts or probabilities indexed by bitstrings "b c1 c0 a".

    Returns the joint probabilities P(b=0, a=1) and P(b=1, a=1), the success
    probability P(a=1), the ratio P(b=1, a=1) / P(b=0, a=1) (9 in theory) and
    the conditional probability P(b=1 | a=1) (0.9 in theory).
    """
    total = sum(distribution.values())
    if total <= 0:
        raise ValueError("empty distribution")

    def prob(keep):
        return sum(v for k, v in distribution.items() if keep(k.replace(" ", ""))) / total

    p_b0_a1 = prob(lambda k: k[0] == "0" and k[-1] == "1")
    p_b1_a1 = prob(lambda k: k[0] == "1" and k[-1] == "1")
    p_success = prob(lambda k: k[-1] == "1")
    return {
        "p_b0_a1": p_b0_a1,
        "p_b1_a1": p_b1_a1,
        "p_success": p_success,
        "ratio": p_b1_a1 / p_b0_a1 if p_b0_a1 > 0 else float("inf"),
        "p_b1_given_a1": p_b1_a1 / (p_b0_a1 + p_b1_a1) if (p_b0_a1 + p_b1_a1) > 0 else float("nan"),
    }


def complete(values: dict) -> dict:
    """Add ratio and conditional probability to a dict holding p_b0_a1 and p_b1_a1."""
    p0, p1 = values["p_b0_a1"], values["p_b1_a1"]
    return {**values, "ratio": p1 / p0, "p_b1_given_a1": p1 / (p0 + p1)}


def two_qubit_gate_count(circuit) -> int:
    """Number of two-qubit gates in a (transpiled) circuit, barriers excluded."""
    return sum(
        1
        for inst in circuit.data
        if inst.operation.num_qubits == 2 and inst.operation.name not in ("barrier", "measure")
    )
