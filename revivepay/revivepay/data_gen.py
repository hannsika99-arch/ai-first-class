"""Synthetic dataset generator.

IMPORTANT: this is SYNTHETIC data created for demonstration. It is not real
Razorpay data and does not come from any real business. The shapes are
realistic for Indian e-commerce: UPI-heavy, INR amounts, common failure
codes, Indian names, merchants and products.
"""
import random

from .models import Transaction

FIRST_NAMES = ["Aarav", "Priya", "Rohan", "Sneha", "Kiran", "Ananya", "Vikram",
               "Divya", "Arjun", "Meera", "Rahul", "Kavya", "Nikhil", "Pooja",
               "Sanjay", "Ishita", "Manoj", "Rekha", "Aditya", "Lakshmi",
               "Hannsika", "Varun", "Nandini", "Tejas", "Shruti"]
LAST_NAMES = ["Sharma", "Patel", "Reddy", "Iyer", "Khan", "Gupta", "Nair",
              "Singh", "Rao", "Verma", "Das", "Menon", "Kaur", "Joshi"]

MERCHANTS_PRODUCTS = [
    ("StyleKart Fashion", "cotton kurti"),
    ("FreshBasket Grocery", "weekly grocery order"),
    ("LearnPro Courses", "Python course"),
    ("FitLife Gym", "monthly gym membership"),
    ("TravelNest", "train ticket booking"),
    ("GlowSkin Beauty", "skincare combo"),
    ("TechBazaar", "wireless earbuds"),
    ("FoodFleet", "dinner order"),
    ("BookWorm Store", "exam preparation books"),
    ("HomeNest Living", "bedsheet set"),
]

# (failure_code, failure_message, weight) — weights roughly match how often
# each failure shows up in Indian payment traffic.
FAILURES = [
    ("UPI_TIMEOUT", "UPI transaction timed out, no response from bank", 26),
    ("INSUFFICIENT_FUNDS", "Insufficient funds in account", 22),
    ("BANK_DOWN", "Issuer bank unavailable / downtime", 14),
    ("AUTH_FAILED", "3D Secure authentication failed", 13),
    ("LIMIT_EXCEEDED", "Daily transaction limit exceeded", 10),
    ("CARD_EXPIRED", "Card expired", 8),
    ("51", "Declined: insufficient funds", 4),
    ("91", "Issuer unavailable", 3),
]

METHODS = [("upi", 55), ("card", 25), ("netbanking", 12), ("wallet", 8)]
CHANNELS = [("whatsapp", 60), ("sms", 25), ("email", 15)]


def _weighted(rng, pairs):
    items = [p[0] for p in pairs]
    weights = [p[1] for p in pairs]
    return rng.choices(items, weights=weights, k=1)[0]


def generate_dataset(n: int = 600, seed: int = 42):
    """Generate n synthetic failed transactions. Deterministic for a seed."""
    rng = random.Random(seed)
    txns = []
    for i in range(n):
        code, message, _ = rng.choices(FAILURES, weights=[f[2] for f in FAILURES], k=1)[0]
        method = _weighted(rng, METHODS)
        # Card-expiry failures only make sense for cards; keep data coherent.
        if code == "CARD_EXPIRED":
            method = "card"
        if code == "UPI_TIMEOUT":
            method = "upi"
        merchant, product = rng.choice(MERCHANTS_PRODUCTS)
        # Log-normal-ish amounts: mostly ₹199–₹2,999, a few large orders.
        amount = round(min(24999, max(99, rng.lognormvariate(6.6, 0.9))), 0)
        txns.append(Transaction(
            txn_id=f"TXN{i+1:04d}",
            customer_name=f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            amount_inr=float(amount),
            method=method,
            failure_code=code,
            failure_message=message,
            hour_of_day=rng.choices(range(24),
                                    weights=[1,1,1,1,1,2,3,5,7,8,8,8,8,7,7,7,8,9,10,10,9,7,4,2])[0],
            past_success_count=rng.choices(range(0, 15),
                                           weights=[18,14,12,10,9,8,7,6,5,4,3,2,1,1,1])[0],
            preferred_channel=_weighted(rng, CHANNELS),
            merchant=merchant,
            product=product,
        ))
    return txns
