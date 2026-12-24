# Jeeves Desktop 🎙️
**Talk to your PC.** A free, open-source, Skydive-style voice/text computer-control app for **Linux + Windows** — no subscription, runs locally, safe actions only.

Inspired by OpenAI Skydive (Dec 2026: voice/text control, live screen, click/type in ChatGPT desktop for Mac/Windows). Jeeves Desktop is the open, lightweight alternative: stdlib Python, browser voice (Chrome/Edge), spoken replies.

## Run
```bash
python3 jeeves.py          # Linux / Windows (py jeeves.py)
# open http://127.0.0.1:8770  -> tap Speak, or type
python3 jeeves.py --self-test
```
## Commands
`open youtube|github|files|terminal|calculator|settings|browser` · `search <topic>` · `open https://…` · `time` · `battery` · `volume up/down` (Linux) · `list files` · `help`

## Safety (by design)
Allow-list only. No arbitrary shell, no delete/format/shutdown/password/payment actions — blocked in code. Server binds 127.0.0.1 only. You stay in control; close the tab/process to stop instantly.

## Roadmap
- [ ] Screen-aware AI planning (bring your own API key)
- [ ] Click/type automation with per-action confirmation
- [ ] Windows volume + app launcher parity
- [ ] Wake word, Dynamic Island integration (Linux)
- [ ] Packaged installers (.deb / .exe)

MIT © Prateek Rai — built in public.
