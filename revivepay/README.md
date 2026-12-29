# RevivePay — AI Revenue Recovery Agent

**Track: AI Revenue Recovery (Razorpay AI Builder Intern)**

> ⚠️ Honest label: all data in this project is **synthetic** and all outcomes are
> **simulated**. This is not real Razorpay data, not production software, and no
> real payments or customers are involved. The point is to demonstrate the agent
> logic and measure it against a baseline in a controlled simulation.

## The problem

When an online payment fails in India — UPI timeout, bank downtime, insufficient
balance, expired card, daily limit hit — most businesses either do nothing or
retry immediately with a generic "payment failed, try again" message. Immediate
retry is often exactly wrong:

- Retrying during **bank downtime** fails again.
- Retrying an **expired card** can never work.
- Retrying before a **daily limit resets** fails again.
- Retrying when the **balance is low** fails until money arrives.

Each failed payment is revenue the business already earned (the customer wanted
to buy) but did not collect. **RevivePay** is an AI agent that reasons about
*why* each payment failed and chooses the right recovery action per transaction.

## How the agent works

For every failed transaction, the agent runs four steps:

1. **Classify** (`revivepay/classifier.py`) — normalise messy gateway failure
   codes/messages into one of six reasons: insufficient funds, bank downtime,
   UPI timeout, card expired, authentication failure, limit exceeded.
2. **Score** (`revivepay/scorer.py`) — estimate recovery probability from the
   failure reason, amount, payment method, customer history and time of day.
   Every adjustment is small and explainable; there is no black box.
3. **Decide** (`revivepay/strategy.py`) — choose retry timing, channel
   (WhatsApp / SMS / email / payment link) and a personalised message:
   - Bank downtime → wait 2 hours, reassuring message ("not your fault")
   - UPI timeout → nudge in 30 minutes with a one-tap retry link
   - Auth failure → nudge in 15 minutes while intent is hot
   - Limit exceeded → retry after the daily limit resets (~20 hours)
   - Insufficient funds → wait ~30 hours, gentle non-embarrassing nudge
   - Card expired → send a payment link (UPI / new card), never retry same card
4. **Measure** (`revivepay/simulator.py`) — simulate outcomes for the agent
   strategy vs a naive immediate-retry baseline, using the *same* random draw
   per transaction (paired comparison), so the difference is caused by the
   strategy, not by luck.

Messages use strong personalised templates by default — **no API key needed**.
If `REVIVEPAY_LLM_API_KEY` is set, an LLM rewrite hook is available, with the
template always kept as fallback.

## Architecture

```mermaid
flowchart LR
    A[Failed transactions<br/>synthetic dataset] --> B[Classifier<br/>why did it fail?]
    B --> C[Scorer<br/>recovery probability]
    C --> D[Strategy agent<br/>timing + channel + message]
    D --> E[Simulator<br/>paired outcomes]
    E --> F[Metrics<br/>agent vs naive baseline]
    D --> G[Web demo dashboard<br/>GitHub Pages]
```

## Results (real numbers from running the simulation)

600 synthetic failed transactions, ₹6,44,808 total failed value
(`python3 main.py`, seed 42):

| Metric | Naive immediate retry | RevivePay agent |
|---|---:|---:|
| Payments recovered | 237 | **446** |
| Recovery rate | 39.5% | **74.33%** |
| Money recovered | ₹2,60,981 | **₹4,75,084** |

**Agent uplift: +209 payments, +₹2,14,103, +34.83 percentage points.**

Recovery by failure reason (agent vs naive):

| Failure reason | Transactions | Agent recovered | Naive recovered | ₹ recovered (agent) |
|---|---:|---:|---:|---:|
| UPI timeout | 149 | 121 | 84 | ₹1,68,636 |
| Insufficient funds | 150 | 94 | 36 | ₹97,654 |
| Bank downtime | 108 | 94 | 53 | ₹83,394 |
| Auth failure | 96 | 78 | 48 | ₹72,868 |
| Limit exceeded | 52 | 36 | 12 | ₹33,399 |
| Card expired | 45 | 23 | 4 | ₹19,133 |

The biggest wins are exactly where naive retry is most wrong: expired cards
(23 vs 4 — a payment link beats retrying a dead card) and insufficient funds
(94 vs 36 — waiting beats retrying an empty account).

## Run it

```bash
# Python engine + metrics report (no dependencies, no API keys)
python3 main.py
python3 main.py --n 1000 --json     # bigger dataset, writes results/metrics.json

# Tests
python3 tests/test_agent.py         # or: python3 -m pytest tests/ -q

# Web demo: just open web/index.html in a browser,
# or deploy the web/ folder free on GitHub Pages.
```

## Tech stack

- **Python 3** (standard library only) — agent engine, synthetic data, simulation, tests
- **HTML / CSS / vanilla JS** — interactive dashboard, canvas charts, no build step, no CDN
- Deterministic seeded randomness everywhere, so results are reproducible

## Project structure

```
revivepay/
  models.py      Transaction + AgentDecision data models
  classifier.py  Step 1: why did the payment fail?
  scorer.py      Step 2: recovery probability
  strategy.py    Step 3: timing, channel, personalised message
  data_gen.py    Synthetic Indian payment dataset generator
  simulator.py   Step 4: agent vs naive paired simulation + metrics
main.py          CLI report
tests/           10 tests for core logic
web/index.html   Interactive demo (GitHub Pages ready)
results/         metrics.json from the latest run
VIDEO_SCRIPT.md  2-minute walkthrough script
```

## Limitations (honest)

- **Synthetic data.** Failure mix, amounts and base recovery rates are realistic
  estimates, not measured production data. Real numbers would differ.
- **Simulation, not A/B test.** The agent's boost and naive penalty per reason
  are stated assumptions in `simulator.py`, not learned from live traffic.
- **No real sending.** Messages are generated and previewed, not sent via
  WhatsApp/SMS/email APIs, and payment links are placeholders.
- **Next steps with real data:** learn base rates and boosts from actual retry
  outcomes, add per-bank downtime detection, respect consent/opt-out rules,
  and A/B test message variants.

## Built by

Hannsika Guthula — B.Tech Information Technology, Aditya University.
Interests: Generative AI, AWS Cloud, DevOps, Python.
