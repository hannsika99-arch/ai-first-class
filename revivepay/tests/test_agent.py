"""Tests for RevivePay core logic. Run: python3 -m pytest tests/ -q
(or plain: python3 tests/test_agent.py)"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from revivepay.classifier import classify
from revivepay.data_gen import generate_dataset
from revivepay.models import Channel, FailureReason, Transaction
from revivepay.scorer import recovery_probability
from revivepay.simulator import simulate
from revivepay.strategy import decide


def make_txn(**overrides):
    base = dict(txn_id="TXN9999", customer_name="Priya Sharma", amount_inr=999.0,
                method="upi", failure_code="UPI_TIMEOUT",
                failure_message="UPI transaction timed out", hour_of_day=14,
                past_success_count=3, preferred_channel="whatsapp",
                merchant="StyleKart Fashion", product="cotton kurti")
    base.update(overrides)
    return Transaction(**base)


def test_classifier_exact_codes():
    assert classify(make_txn(failure_code="INSUFFICIENT_FUNDS")) == FailureReason.INSUFFICIENT_FUNDS
    assert classify(make_txn(failure_code="51")) == FailureReason.INSUFFICIENT_FUNDS
    assert classify(make_txn(failure_code="BANK_DOWN")) == FailureReason.BANK_DOWNTIME
    assert classify(make_txn(failure_code="CARD_EXPIRED")) == FailureReason.CARD_EXPIRED


def test_classifier_keyword_fallback():
    txn = make_txn(failure_code="XYZ_UNKNOWN", failure_message="OTP authentication failed")
    assert classify(txn) == FailureReason.AUTH_FAILURE
    txn = make_txn(failure_code="", failure_message="something weird happened")
    assert classify(txn) == FailureReason.UNKNOWN


def test_scorer_bounds_and_ordering():
    bank = recovery_probability(make_txn(), FailureReason.BANK_DOWNTIME)
    expired = recovery_probability(make_txn(), FailureReason.CARD_EXPIRED)
    assert 0.02 <= expired < bank <= 0.97
    loyal = recovery_probability(make_txn(past_success_count=10), FailureReason.UPI_TIMEOUT)
    new = recovery_probability(make_txn(past_success_count=0), FailureReason.UPI_TIMEOUT)
    assert loyal > new


def test_strategy_expired_card_gets_payment_link():
    d = decide(make_txn(failure_code="CARD_EXPIRED", method="card"))
    assert d.channel == Channel.PAYMENT_LINK
    assert "expired" in d.message.lower()


def test_strategy_insufficient_funds_waits():
    d = decide(make_txn(failure_code="INSUFFICIENT_FUNDS"))
    assert d.retry_delay_hours >= 24  # never retry immediately


def test_strategy_limit_waits_for_reset():
    d = decide(make_txn(failure_code="LIMIT_EXCEEDED"))
    assert d.retry_delay_hours >= 12


def test_message_is_personalised():
    d = decide(make_txn())
    assert "Priya" in d.message and "999" in d.message and "cotton kurti" in d.message


def test_dataset_is_deterministic_and_sized():
    a = generate_dataset(600, seed=42)
    b = generate_dataset(600, seed=42)
    assert len(a) == 600
    assert [t.txn_id for t in a] == [t.txn_id for t in b]
    assert all(t.amount_inr > 0 for t in a)


def test_simulation_agent_beats_naive():
    txns = generate_dataset(600, seed=42)
    _, m = simulate(txns)
    assert m["agent"]["recovery_rate_pct"] > m["naive_baseline"]["recovery_rate_pct"]
    assert m["agent"]["amount_recovered_inr"] > m["naive_baseline"]["amount_recovered_inr"]
    assert m["uplift"]["extra_recoveries"] > 0


def test_simulation_is_deterministic():
    txns = generate_dataset(200, seed=1)
    _, m1 = simulate(txns, seed=7)
    _, m2 = simulate(txns, seed=7)
    assert m1 == m2


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"\nAll {len(tests)} tests passed.")
