#!/usr/bin/env python3
"""RevivePay CLI — run the agent over synthetic failed payments.

Usage:
    python3 main.py              # 600 synthetic transactions, print report
    python3 main.py --n 1000     # bigger dataset
    python3 main.py --json       # also write results/metrics.json

All data is synthetic and all outcomes are simulated. No real payments,
no real customer data, no API keys required.
"""
import argparse
import json
import os

from revivepay.data_gen import generate_dataset
from revivepay.simulator import simulate


def inr(x):
    return f"₹{x:,.0f}"


def main():
    parser = argparse.ArgumentParser(description="RevivePay revenue-recovery agent (simulation)")
    parser.add_argument("--n", type=int, default=600, help="number of synthetic transactions")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--json", action="store_true", help="write results/metrics.json")
    args = parser.parse_args()

    txns = generate_dataset(n=args.n, seed=args.seed)
    rows, m = simulate(txns)

    print("=" * 64)
    print("RevivePay — AI Revenue Recovery Agent (SYNTHETIC SIMULATION)")
    print("=" * 64)
    print(f"Failed transactions analysed : {m['total_transactions']}")
    print(f"Total failed value           : {inr(m['total_failed_value_inr'])}")
    print()
    print(f"{'':28}{'Naive retry':>16}{'RevivePay agent':>18}")
    print(f"{'Recovered payments':28}{m['naive_baseline']['recovered_count']:>16}"
          f"{m['agent']['recovered_count']:>18}")
    print(f"{'Recovery rate':28}{m['naive_baseline']['recovery_rate_pct']:>15}%"
          f"{m['agent']['recovery_rate_pct']:>17}%")
    print(f"{'Money recovered':28}{inr(m['naive_baseline']['amount_recovered_inr']):>16}"
          f"{inr(m['agent']['amount_recovered_inr']):>18}")
    print()
    print(f"Agent uplift: +{m['uplift']['extra_recoveries']} payments, "
          f"+{inr(m['uplift']['extra_amount_inr'])}, "
          f"+{m['uplift']['recovery_rate_points']} percentage points")
    print()
    print("Recovery by failure reason (agent vs naive):")
    for reason, g in m["by_reason"].items():
        print(f"  {reason:22} n={g['count']:4}  agent={g['agent_recovered']:4}  "
              f"naive={g['naive_recovered']:4}  recovered={inr(g['agent_amount'])}")
    print()
    print("Recovery by channel chosen by agent:")
    for channel, g in m["by_channel"].items():
        print(f"  {channel:22} n={g['count']:4}  recovered={g['agent_recovered']:4}  "
              f"amount={inr(g['agent_amount'])}")
    print()
    print("Sample agent decisions:")
    for r in rows[:3]:
        d = r["decision"]
        print(f"  [{r['txn'].txn_id}] {d.reason.value} | p={d.recovery_probability} | "
              f"retry in {d.retry_delay_hours}h via {d.channel.value}")
        print(f"      \"{d.message}\"")

    if args.json:
        os.makedirs("results", exist_ok=True)
        with open("results/metrics.json", "w") as f:
            json.dump(m, f, indent=2)
        print("\nWrote results/metrics.json")


if __name__ == "__main__":
    main()
