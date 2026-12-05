#!/usr/bin/env python3
"""Compose the daily brief and append it to feed.json.

Reads state.json if it exists (pushed from the dashboard), otherwise posts a
generic nudge. Runs from the GitHub Action at 08:30 UTC, or by hand:

    python scripts/daily_brief.py
"""

import json
import os
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "feed.json"
STATE = ROOT / "state.json"
MAX_ITEMS = 200


def load(path, default):
    if not path.exists():
        return default
    try:
        # utf-8-sig: tolerate the BOM that Windows editors and PowerShell add
        return json.loads(path.read_text(encoding="utf-8-sig") or "null") or default
    except json.JSONDecodeError:
        return default


def days_since(iso):
    if not iso:
        return 999
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - d).days
    except ValueError:
        return 999


def build():
    today = date.today().isoformat()
    feed = load(FEED, [])
    raw = load(STATE, {})

    # feed entries are posted once a day; skip if one already exists for today
    for entry in reversed(feed):
        if entry.get("agent") == "Brief" and str(entry.get("ts", ""))[:10] == today:
            print("brief already posted today")
            return None

    state = raw.get("state", raw) if isinstance(raw, dict) else {}
    parts = []

    if state:
        updated = raw.get("updatedAt") if isinstance(raw, dict) else None
        if updated:
            age = (datetime.now(timezone.utc).timestamp() * 1000 - float(updated)) / 86400000
            if age >= 2:
                parts.append(f"snapshot {int(age)}d old — open the app and push")

        open_today = [t for t in state.get("today", []) if not t.get("done")]
        if open_today:
            first = str(open_today[0].get("text", ""))[:48]
            parts.append(f"{len(open_today)} open today — start with: {first}")
        else:
            parts.append("nothing queued today")

        projects = state.get("projects", [])
        stalling = [
            p for p in projects
            if p.get("status") not in ("done",) and days_since(p.get("touched")) >= 5
        ]
        if stalling:
            name = str(stalling[0].get("name", ""))[:36]
            parts.append(f"{len(stalling)} stalling ({name})")

        waiting = [w for w in state.get("waiting", []) if not w.get("done")]
        if waiting:
            parts.append(f"{len(waiting)} waiting on your reply")

        owed = sum(float(m.get("amount") or 0)
                   for m in state.get("money", []) if not m.get("paid"))
        if owed > 0:
            parts.append(f"£{owed:,.0f} owed to you")

        rules = state.get("rules", [])
        if rules:
            done = len([r for r in rules if r.get("done")])
            parts.append(f"non-negotiables {done}/{len(rules)}")
    else:
        parts.append("no snapshot yet — open the app and push your state")

    if not parts:
        parts.append("open the dashboard and pick one thing")

    msg = " · ".join(parts)
    if len(msg) > 200:
        msg = msg[:197].rstrip() + "…"

    return {
        "agent": "Brief",
        "msg": msg,
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main():
    entry = build()
    if not entry:
        return

    feed = load(FEED, [])
    feed.append(entry)
    feed = feed[-MAX_ITEMS:]
    FEED.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"posted: {entry['msg']}")


if __name__ == "__main__":
    main()
