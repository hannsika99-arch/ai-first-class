"""Step 2 of the agent: score how likely this payment is to be recovered.

The score starts from a base rate per failure reason (learned from industry
patterns: a bank-downtime failure is very recoverable, an expired card less
so), then adjusts for amount, payment method, customer history and time of
day. Every adjustment is small and explainable — no black box.
"""
from .models import FailureReason, Transaction

# Base recovery probability per reason, before any smart retry strategy.
BASE_RATES = {
    FailureReason.BANK_DOWNTIME: 0.72,      # not the customer's fault; retry works
    FailureReason.UPI_TIMEOUT: 0.64,        # often succeeds on a second attempt
    FailureReason.AUTH_FAILURE: 0.52,       # customer just needs to re-authenticate
    FailureReason.LIMIT_EXCEEDED: 0.46,     # works after the daily limit resets
    FailureReason.INSUFFICIENT_FUNDS: 0.30, # depends on when money arrives
    FailureReason.CARD_EXPIRED: 0.22,       # needs a brand-new card from customer
    FailureReason.UNKNOWN: 0.32,
}


def recovery_probability(txn: Transaction, reason: FailureReason) -> float:
    """Estimate P(recovery) for one failed transaction, clamped to [0.02, 0.97]."""
    p = BASE_RATES[reason]

    # Loyal customers (paid successfully before) come back more often.
    p += min(txn.past_success_count, 10) * 0.012

    # Small amounts are easier to recover than large ones.
    if txn.amount_inr <= 499:
        p += 0.05
    elif txn.amount_inr >= 5000:
        p -= 0.07
    elif txn.amount_inr >= 2000:
        p -= 0.03

    # UPI retries are one-tap; netbanking retries are painful.
    p += {"upi": 0.04, "wallet": 0.02, "card": 0.0, "netbanking": -0.04}.get(txn.method, 0.0)

    # Failures late at night recover worse (customer is asleep / distracted).
    if txn.hour_of_day >= 23 or txn.hour_of_day <= 5:
        p -= 0.05

    return round(max(0.02, min(0.97, p)), 4)
