# Command Centre

A single-file, phone-first dashboard for someone with ADHD running ~10 projects at once.
No build step, no dependencies, no backend.

**Live:** https://lifford07.github.io/command-centre/

## Screens

**Now** — the morning brief, in the order it should be read:

- **Headline** — one task. Done or change it, nothing else.
- **Waiting on you** — people blocked on your reply, with an age stamp, a copy-ready reply, and `Replied ✓`.
- **Today — 3 only** — refuses a fourth. Anything unfinished carries over to the next day marked `CARRIED`.
- **Non-negotiables** — six daily boxes that reset at midnight.
- **Focus** — 25-minute ring timer.
- **Owed to you** — running total of unpaid invoices.
- **Shipped** — days since last real delivery, plus a one-tap log.

**Projects** — status, days since touched, and a red `STALLING` flag after 5 days. Tap a card to mark it touched; tap the pill to cycle SHIP → ACTIVE → STUCK → DONE.

**Feed** — colour-coded agent messages, unread dots, `stale` after 6 hours.

## Feeding it from agents

`feed.py` appends one line and pushes it. Any agent can run it:

```bash
python feed.py Claude "Handover written to memory/2026-12-05-claude.md"
python feed.py DeepSeek "Invoice PDFs rebuilt"
echo "v2 deployed" | python feed.py Ollama
python feed.py Me "Sent the invoice" --no-push
```

The dashboard polls both `feed.json` (same origin) and
`raw.githubusercontent.com/Lifford07/command-centre/main/feed.json` every 60 seconds.
Raw updates the instant an agent pushes — no Pages rebuild wait.

`feed.json` format:

```json
[{ "agent": "Claude", "msg": "Handover written", "ts": "2026-12-05T09:00:00Z" }]
```

## Install

Open the Pages URL on your phone → Share → **Add to Home Screen**. `manifest.json` and
`sw.js` give it a standalone window, a real icon, and offline loading of the shell.

## Daily brief (GitHub Action)

`.github/workflows/daily-brief.yml` runs at **08:30 UTC** every day (08:30 GMT in winter,
09:30 during BST) and posts a `Brief` entry to the feed: open items and the first one to
start, stalling projects, replies waiting, money owed, non-negotiables count.

It can only report what is in the repo, so it reads `state.json`, which the dashboard writes
when you connect a token. With no snapshot it says so instead of inventing numbers.

Run it by hand: **Actions → Daily brief → Run workflow**.

### Connecting the token

1. GitHub → Settings → Developer settings → Personal access tokens → **Fine-grained tokens**.
2. Repository access: **only** `command-centre`. Permissions: **Contents: Read and write**.
3. Paste it into **Projects → Cloud sync** in the app.

The token is stored in that browser's `localStorage`, never committed and never included in
exports. `state.json` **is** public once pushed — keep client names out of it.

## Storage

State lives in `localStorage` **per device and per origin**. The phone and desktop are
separate copies. Export a JSON backup from the Projects tab — the tab shows how long it
has been, and flags it overdue after 7 days.

## Files

| File | Purpose |
|---|---|
| `index.html` | the whole app |
| `feed.json` | agent messages, written by `feed.py` |
| `feed.py` | CLI for agents to post to the feed |
| `manifest.json`, `sw.js` | installable + offline |
| `icon-192.png`, `icon-512.png` | home-screen icon |

## Repo is public

All seed data is generic. Do not put client names, bank details or anything confidential
into this repo — the app is public, and so is `feed.json`.
