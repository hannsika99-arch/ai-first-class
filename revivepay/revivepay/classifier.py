"""Step 1 of the agent: classify WHY a payment failed.

Real gateways return messy codes and messages. The agent first tries an
exact code lookup, then falls back to keyword matching on the message.
This mirrors how a production system would normalise gateway responses
before deciding what to do.
"""
from .models import FailureReason, Transaction

# Exact gateway failure codes -> normalised reason.
CODE_MAP = {
    "INSUFFICIENT_FUNDS": FailureReason.INSUFFICIENT_FUNDS,
    "51": FailureReason.INSUFFICIENT_FUNDS,          # ISO-8583 style card code
    "BANK_DOWN": FailureReason.BANK_DOWNTIME,
    "ISSUER_UNAVAILABLE": FailureReason.BANK_DOWNTIME,
    "91": FailureReason.BANK_DOWNTIME,
    "UPI_TIMEOUT": FailureReason.UPI_TIMEOUT,
    "TXN_TIMEOUT": FailureReason.UPI_TIMEOUT,
    "CARD_EXPIRED": FailureReason.CARD_EXPIRED,
    "54": FailureReason.CARD_EXPIRED,
    "AUTH_FAILED": FailureReason.AUTH_FAILURE,
    "OTP_FAILED": FailureReason.AUTH_FAILURE,
    "LIMIT_EXCEEDED": FailureReason.LIMIT_EXCEEDED,
    "DAILY_LIMIT": FailureReason.LIMIT_EXCEEDED,
}

# Keyword fallback when the code is unknown / missing.
KEYWORD_MAP = [
    (("insufficient", "low balance", "not enough"), FailureReason.INSUFFICIENT_FUNDS),
    (("down", "unavailable", "maintenance"), FailureReason.BANK_DOWNTIME),
    (("timeout", "timed out", "no response"), FailureReason.UPI_TIMEOUT),
    (("expired", "expiry"), FailureReason.CARD_EXPIRED),
    (("authentication", "otp", "3d secure", "password"), FailureReason.AUTH_FAILURE),
    (("limit", "exceeded"), FailureReason.LIMIT_EXCEEDED),
]


def classify(txn: Transaction) -> FailureReason:
    """Return the normalised failure reason for a transaction."""
    code = (txn.failure_code or "").strip().upper()
    if code in CODE_MAP:
        return CODE_MAP[code]
    message = (txn.failure_message or "").lower()
    for keywords, reason in KEYWORD_MAP:
        if any(word in message for word in keywords):
            return reason
    return FailureReason.UNKNOWN
