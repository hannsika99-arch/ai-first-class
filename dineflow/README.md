# DineFlow — Smart Dining. Less Waiting.

A working demo prototype of **DineFlow**, a business platform for busy
restaurants. The hero feature is a **remote virtual queue with travel-aware
"leave now" timing**: customers join from home, see their live position, and
are told exactly when to leave so their table is ready on arrival. Around that
wedge, the demo shows the full vision — QR ordering, kitchen display, waiter
coordination, host dashboard and billing.

> **Honest status:** demo/prototype for validation. All data is synthetic,
> the demo restaurant ("Rayudu Gari Military Hotel") is illustrative and is
> **not** a paying customer or agreed pilot yet, and no real payments,
> SMS or WhatsApp messages are processed.

## Features (all working in the demo)

- **Customer view**
  - Join remote queue (name, party size, travel time, optional phone)
  - Live position, estimated wait, and leave-now advice
    ("Relax at home — leave in 20 min" → "Leave now!")
  - Table-ready banner when the host calls/seats you
  - QR menu with Military Hotel-style dishes and ₹ prices, cart, order placement
  - Live bill with GST; water/plates/bill requests to the waiter
- **Host / Manager dashboard**
  - Live queue (remote + walk-ins), call next, seat party at a fitting free table
  - Table map (free / occupied / cleaning, tap to cycle)
  - Stats: parties in queue, average estimated wait, walkouts saved,
    remote parties seated, today's demo revenue/orders
  - Add walk-ins; **Simulate peak hour** button streams new parties and orders
- **Kitchen display** — tickets flow New → Preparing → Ready with elapsed timers
  (turn red after 15 minutes)
- **Waiter view** — ready-to-serve orders and open table requests
- **Business view** — value props, pricing and pilot plan (below)
- State is shared across views (in-memory + `localStorage`), so an order placed
  as a customer instantly appears in the kitchen, and seating a party updates
  the customer's screen. Mobile-first, no build step, no external CDN.

## How to run

Open `index.html` in any browser — that's it.

To deploy free on GitHub Pages: push this folder to a repo, then
**Settings → Pages → Deploy from branch `main`, folder `/ (root)`**
(or put `index.html` at the repo root). The demo URL will be
`https://<username>.github.io/<repo>/`.

## 2-minute demo script

1. **Customer:** join the queue as yourself, 25 min travel → see position,
   estimated wait and "leave in X min" advice.
2. **Host:** tap *Simulate peak hour*, watch parties arrive; seat the first
   party and see walkouts-saved increase.
3. **Customer:** add Military Mutton Curry + biryani, place the order.
4. **Kitchen:** start preparing → mark ready (watch the timer).
5. **Waiter:** serve it; clear a water request.
6. **Customer:** show the live bill. **Business:** pricing + pilot plan.

## Business model

| Plan | Price | For |
|---|---|---|
| Founding pilot | ₹999/month | First pilot restaurant, during validation |
| Standard | ₹1,999/month | Busy restaurants after validation |

Value: fewer walkouts (guests wait at home instead of leaving), faster table
turnover (QR ordering starts the kitchen earlier, instant bills), and staff
coordination (host/kitchen/waiter each get one live screen). Pricing is a
hypothesis to validate — test ₹999 first; keep ₹1,999 only if baseline
walkout numbers justify it.

## Pilot validation plan (4 weeks)

1. **Week 1:** Owner interview; measure baseline wait / walkouts / table
   turnover on a peak day.
2. **Week 2:** Manual WhatsApp concierge test of the remote queue.
3. **Week 3:** This platform live for queue + QR ordering; train staff.
4. **Week 4:** Compare vs baseline; agree success numbers
   (e.g. no-shows < ~15%, arrival within ~15 min of estimate) and price.

## Architecture

Single-page app (`index.html`, vanilla HTML/CSS/JS, no dependencies).
A small state store (`queue`, `tables`, `orders`, `requests`, `stats`)
persisted to `localStorage`; each role view renders from the same state.
Wait estimation: parties ahead × ~9 min seating cadence, offset by free
tables; leave-now = estimated wait − travel time.

## Roadmap

- WhatsApp queue alerts and two-way confirmation
- Real payments (UPI/card payment links) and POS integration
- Reservations, loyalty/repeat-guest offers
- Multi-restaurant admin, analytics (walkouts, turnover, peak forecasting)
- Backend (accounts, realtime sync across devices) after pilot validation

Built by Hannsika Guthula.
