# Jeeves Desktop 🎙️
**Bolo, Jeeves kar dega.** A free, open-source, Skydive-style voice/text computer-control app for **Linux + Windows** — no subscription, runs locally, safe actions only.

Inspired by OpenAI Skydive and open alternatives like [Jiwa](https://github.com/AryaBandhu/jiwa) (floating bar, Hinglish) and [Freedive](https://github.com/LarryWg/freedive) (watch each step, tap stop). All code here is original.

## Jeeves Island (Linux) — Super+Space
![Jeeves Island Liquid Glass](screenshots/island-liquid-glass.png)

**v0.3 Liquid Glass UI:** translucent gradient pill with specular edge + soft shadow, springy fade/expand entrance, fade-out exit, animated equaliser bars, glowing mic pulse, glass entry/buttons, gradient avatar.
```bash
sh scripts/install-linux.sh     # installs app + offline voice + Super+Space
```
- **Super+Space** → Dynamic-Island-style pill appears, starts listening (offline Vosk small Indian-English model, only while active — nothing runs when off)
- **Super+Space again / Esc / ■ stop** → island disappears, listening stops completely
- Watch each step in the pill: Listening → Doing → reply. Type instead of speaking any time.
- Also mirrors state to `~/.jeeves-state` for the macbook-that-isnt Dynamic Island top bar.

## Web UI (Linux + Windows)
```bash
python3 jeeves.py          # open http://127.0.0.1:8770 -> tap Speak, or type
python3 jeeves.py --self-test
```

## Commands (English + Hinglish)
`open youtube|github|files|terminal|calculator|settings|browser` · `youtube kholo` · `search <topic>` · `open https://…` · `time` / `kitne baje` · `battery` / `battery kitni` · `volume up/down` / `awaaz badhao` · `screenshot lo` · `list files` · `help` / `madad`

## Safety (by design)
Allow-list only. No arbitrary shell, no delete/format/shutdown/password/payment actions — blocked in code. Server binds 127.0.0.1 only. Voice is offline; no audio leaves the machine. Press Super+Space/Esc to stop instantly.

## v1.0 — best of Jiwa + Freedive, original
Multi-step plans ("open youtube and search bgmi then time"), workflows
(study/news/coding/music mode), watch each step in the island, stop cancels,
journal/history, notes, media controls, system status, more apps
(code/spotify/whatsapp/gmail/maps). See ARCHITECTURE.md.

## Roadmap
- [ ] Screen-aware AI planning (bring your own API key)
- [ ] Click/type automation with per-action confirmation
- [ ] Windows island overlay + volume parity
- [ ] Wake word ("Hey Jeeves")
- [ ] Packaged installers (.deb / .exe)

MIT © Prateek Rai — built in public.
