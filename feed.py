#!/usr/bin/env python3
"""Append one line to Command Centre's agent feed and push it.

Any agent (or you) can call this. The dashboard polls
raw.githubusercontent.com every 60 seconds, so a push shows up almost
immediately — no Pages rebuild needed.

Usage:
    python feed.py Claude "Handover written to memory/2026-12-05.md"
    python feed.py DeepSeek "Invoice PDFs rebuilt"
    echo "Done: deployed v2" | python feed.py Ollama

Options:
    --no-push    write locally, skip git commit/push

Exit codes: 0 ok, 1 git step failed (entry is still saved locally).
"""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

FEED = Path(__file__).resolve().parent / "feed.json"
MAX_ITEMS = 200


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = {a for a in argv if a.startswith("--")}

    if not args:
        print(__doc__)
        return 2

    if len(args) >= 2:
        agent, msg = args[0], " ".join(args[1:])
    else:
        agent, msg = "Agent", args[0]

    msg = msg.strip()
    if not msg:
        print("Empty message, nothing to post.")
        return 2

    feed = []
    if FEED.exists():
        try:
            feed = json.loads(FEED.read_text(encoding="utf-8") or "[]")
            if not isinstance(feed, list):
                feed = []
        except json.JSONDecodeError:
            print("feed.json is not valid JSON — refusing to overwrite it.")
            return 2

    entry = {
        "agent": agent,
        "msg": msg,
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    feed.append(entry)
    feed = feed[-MAX_ITEMS:]
    FEED.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"posted: [{agent}] {msg}")

    if "--no-push" in flags:
        return 0

    repo = FEED.parent
    for cmd in (
        ["git", "-C", str(repo), "pull", "--rebase", "--autostash", "--quiet"],
        ["git", "-C", str(repo), "add", "feed.json"],
        ["git", "-C", str(repo), "commit", "-m", f"feed: {agent} — {msg[:60]}"],
        ["git", "-C", str(repo), "push", "--quiet"],
    ):
        r = run(cmd)
        if r.returncode != 0:
            out = (r.stderr or r.stdout or "").strip()
            print(f"git step failed: {' '.join(cmd[:4])}\n  {out[:300]}")
            print("Entry saved locally; push it yourself or fix auth.")
            return 1

    print("pushed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
