# Architecture — studied, combined, original

Studied (MIT-licensed, architecture/ideas only, no code copied):
- **Jiwa** (Windows/Mac, Electron): floating toggle bar, Hinglish local commands
  with no API key, optional AI providers, task plans, workflows, journal,
  approvals, window/app control, screenshot folder, wake word.
- **Freedive** (Android, Kotlin): overlay companion over other apps, watch each
  step, tap Stop to cancel pending steps, chat without control permission,
  screenshots as a separate permission, model choice, on-device option.

## Jeeves Desktop v1.0 (Linux + Windows, Python stdlib, original)
- `jeeves_desktop/island.py` — Liquid Glass Super+Space island (GTK), offline
  Vosk voice only while active, step-by-step status, Esc/stop cancels.
- `jeeves_desktop/engine.py` — planner (multi-step + workflows like
  "study mode"), journal (~/.local/share/jeeves-desktop/journal.jsonl),
  cancellation.
- `jeeves_desktop/actions.py` — safe allow-list only: apps/sites/search,
  media, notes, system, volume/brightness, screenshot, scroll/type when
  xdotool/wtype present. Destructive/password/payment/shutdown blocked.
- `jeeves.py` — localhost web UI (Linux+Windows) with steps + history.

Deliberately not copied / not included: arbitrary click-anything automation,
screen streaming to cloud AI, wake-word always-listening. Roadmap: optional
BYO-key AI planner with per-action approval, Windows island, installers.
