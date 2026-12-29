"""Data models for RevivePay.

A Transaction is one failed payment attempt. An AgentDecision is what the
agent decides to do about it. Keeping these as plain dataclasses makes the
whole pipeline easy to explain and test.
"""
from dataclasses import dataclass, field
from enum import Enum


class FailureReason(str, Enum):
    INSUFFICIENT_FUNDS = "insufficient_funds"
    BANK_DOWNTIME = "bank_downtime"
    UPI_TIMEOUT = "upi_timeout"
    CARD_EXPIRED = "card_expired"
    AUTH_FAILURE = "auth_failure"
    LIMIT_EXCEEDED = "limit_exceeded"
    UNKNOWN = "unknown"


class Channel(str, Enum):
    WHATSAPP = "whatsapp"
    SMS = "sms"
    EMAIL = "email"
    PAYMENT_LINK = "payment_link"


@dataclass
class Transaction:
    txn_id: str
    customer_name: str
    amount_inr: float
    method: str               # upi | card | netbanking | wallet
    failure_code: str         # raw code from the payment gateway
    failure_message: str      # raw human-readable message from the gateway
    hour_of_day: int          # 0-23, when the payment failed
    past_success_count: int   # how many times this customer paid successfully before
    preferred_channel: str    # whatsapp | sms | email
    merchant: str
    product: str


@dataclass
class AgentDecision:
    txn_id: str
    reason: FailureReason
    recovery_probability: float       # 0.0 - 1.0, agent's estimate
    retry_delay_hours: float          # when to retry / nudge
    channel: Channel
    message: str                      # personalised recovery message
    rationale: str                    # why the agent chose this (explainability)
    max_attempts: int = 3
    metadata: dict = field(default_factory=dict)
