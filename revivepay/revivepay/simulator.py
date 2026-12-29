"""Simulation: agent strategy vs naive baseline.

We cannot know real outcomes without production data, so we simulate them
honestly and label everything as simulation:

- Each transaction has a base recovery probability (from scorer.py).
- NAIVE baseline: retry immediately with a generic message. For several
  failure reasons this actively hurts (retrying during bank downtime,
  retrying an expired card, retrying before a limit resets), so the naive
  probability is the base rate multiplied by a penalty.
- AGENT: right timing + right channel + personalised message lifts the
  probability by a reason-specific boost.

Both policies are evaluated on the SAME random draw per transaction
(paired comparison), so the difference is caused by the strategy, not luck.
"""
import random
from collections import defaultdict

from .models import FailureReason
from .strategy import decide

# How much the agent's timing/channel/message lifts recovery probability.
AGENT_BOOST = {
    FailureReason.BANK_DOWNTIME: 0.10,
    FailureReason.UPI_TIMEOUT: 0.12,
    FailureReason.AUTH_FAILURE: 0.14,
    FailureReason.LIMIT_EXCEEDED: 0.18,
    FailureReason.INSUFFICIENT_FUNDS: 0.16,
    FailureReason.CARD_EXPIRED: 0.20,
    FailureReason.UNKNOWN: 0.08,
}

# How much naive immediate retry hurts (multiplier on base probability).
NAIVE_PENALTY = {
    FailureReason.BANK_DOWNTIME: 0.55,   # bank still down
    FailureReason.UPI_TIMEOUT: 0.80,
    FailureReason.AUTH_FAILURE: 0.75,
    FailureReason.LIMIT_EXCEEDED: 0.35,  # limit still exhausted
    FailureReason.INSUFFICIENT_FUNDS: 0.45,  # money hasn't arrived yet
    FailureReason.CARD_EXPIRED: 0.25,    # same expired card
    FailureReason.UNKNOWN: 0.70,
}


def simulate(txns, seed: int = 7):
    """Run both policies over the dataset and return metrics + decisions."""
    rng = random.Random(seed)
    rows = []
    for txn in txns:
        decision = decide(txn)
        base = decision.recovery_probability
        p_agent = min(0.97, base + AGENT_BOOST[decision.reason])
        p_naive = base * NAIVE_PENALTY[decision.reason]
        draw = rng.random()  # same draw for both policies (paired)
        rows.append({
            "txn": txn,
            "decision": decision,
            "p_agent": round(p_agent, 4),
            "p_naive": round(p_naive, 4),
            "agent_recovered": draw < p_agent,
            "naive_recovered": draw < p_naive,
        })
    return rows, compute_metrics(rows)


def compute_metrics(rows):
    total = len(rows)
    total_value = sum(r["txn"].amount_inr for r in rows)
    agent_rec = [r for r in rows if r["agent_recovered"]]
    naive_rec = [r for r in rows if r["naive_recovered"]]

    def breakdown(key_fn):
        groups = defaultdict(lambda: {"count": 0, "agent_recovered": 0,
                                      "naive_recovered": 0, "agent_amount": 0.0})
        for r in rows:
            g = groups[key_fn(r)]
            g["count"] += 1
            g["agent_recovered"] += int(r["agent_recovered"])
            g["naive_recovered"] += int(r["naive_recovered"])
            if r["agent_recovered"]:
                g["agent_amount"] += r["txn"].amount_inr
        return {k: dict(v) for k, v in sorted(groups.items())}

    return {
        "total_transactions": total,
        "total_failed_value_inr": round(total_value, 2),
        "agent": {
            "recovered_count": len(agent_rec),
            "recovery_rate_pct": round(100 * len(agent_rec) / total, 2),
            "amount_recovered_inr": round(sum(r["txn"].amount_inr for r in agent_rec), 2),
        },
        "naive_baseline": {
            "recovered_count": len(naive_rec),
            "recovery_rate_pct": round(100 * len(naive_rec) / total, 2),
            "amount_recovered_inr": round(sum(r["txn"].amount_inr for r in naive_rec), 2),
        },
        "uplift": {
            "extra_recoveries": len(agent_rec) - len(naive_rec),
            "extra_amount_inr": round(
                sum(r["txn"].amount_inr for r in agent_rec)
                - sum(r["txn"].amount_inr for r in naive_rec), 2),
            "recovery_rate_points": round(
                100 * (len(agent_rec) - len(naive_rec)) / total, 2),
        },
        "by_reason": breakdown(lambda r: r["decision"].reason.value),
        "by_channel": breakdown(lambda r: r["decision"].channel.value),
        "by_method": breakdown(lambda r: r["txn"].method),
    }
