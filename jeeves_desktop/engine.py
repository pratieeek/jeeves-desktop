"""Jeeves engine: planner + journal + workflows (original).

Combines ideas studied from Jiwa (local Hinglish commands, task plans,
workflows, journal, approvals) and Freedive (watch each step, stop/cancel,
overlay reply) — implemented from scratch, safe allow-list only.
"""
import json, re, threading, time
from pathlib import Path
from .actions import handle as _handle_one, normalize

JOURNAL = Path.home() / ".local/share/jeeves-desktop/journal.jsonl"
WORKFLOWS = {
    "study mode": ["open youtube", "search lofi study music"],
    "padhai mode": ["open youtube", "search lofi study music"],
    "news mode": ["open browser", "search india news today"],
    "khabar mode": ["open browser", "search india news today"],
    "coding mode": ["open code", "open github"],
    "music mode": ["open spotify"],
    "gana mode": ["open spotify"],
}
_cancel = threading.Event()

def cancel(): _cancel.set()
def plan(text):
    """Split 'open youtube and search bgmi, then time' into steps."""
    t = normalize(text.strip().lower())
    if t in WORKFLOWS: return list(WORKFLOWS[t])
    parts = re.split(r"\s+(?:and then|then|aur phir|phir|and|aur)\s+|;\s*", t)
    return [p.strip() for p in parts if p.strip()] or [t]

def _journal(entry):
    try:
        JOURNAL.parent.mkdir(parents=True, exist_ok=True)
        with JOURNAL.open("a") as f: f.write(json.dumps(entry) + "\n")
    except OSError: pass

def history(limit=20):
    try:
        lines = JOURNAL.read_text().splitlines()[-limit:]
        return [json.loads(x) for x in lines]
    except Exception: return []

def run(text, on_step=None):
    """Execute plan step-by-step; on_step(i,total,step,reply). Cancellable."""
    _cancel.clear()
    steps = plan(text); replies = []
    for i, step in enumerate(steps, 1):
        if _cancel.is_set():
            replies.append("Stopped."); break
        if on_step: on_step(i, len(steps), step, None)
        reply = _handle_one(step)
        replies.append(reply)
        if on_step: on_step(i, len(steps), step, reply)
        _journal({"ts": int(time.time()), "cmd": step, "reply": reply})
    return " ".join(replies)

def handle(text): return run(text)
