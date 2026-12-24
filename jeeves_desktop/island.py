#!/usr/bin/env python3
"""Jeeves Island — Liquid Glass floating voice bar (Linux/GTK3).

Super+Space: glass pill springs in + listens (offline Vosk if installed,
typing always works). Super+Space again / Esc / stop: fades out, listening
stops completely. Original code, inspired by open Skydive alternatives.
"""
import os, signal, subprocess, sys, threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jeeves_desktop.engine import run as engine_run, cancel as engine_cancel

PID_FILE = Path.home() / ".cache/jeeves-desktop/island.pid"
STATE_FILE = Path.home() / ".jeeves-state"
MODEL_DIRS = [Path.home() / ".local/share/jeeves-desktop/model"]

CSS = b"""
* { font-family: Inter, "SF Pro Display", system-ui, sans-serif; }
window { background: transparent; }
#island {
  background-image: linear-gradient(to bottom,
    rgba(255,255,255,0.22), rgba(255,255,255,0.07) 38%,
    rgba(24,18,46,0.74) 72%, rgba(12,9,28,0.88));
  border: 1px solid rgba(255,255,255,0.38);
  border-radius: 999px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.55),
              inset 0 -1px 0 rgba(255,255,255,0.10),
              inset 1px 0 0 rgba(255,255,255,0.14),
              0 18px 44px rgba(0,0,0,0.45),
              0 4px 14px rgba(88,28,135,0.35);
  padding: 10px 14px 8px 14px;
}
#avatar {
  background-image: linear-gradient(135deg, #c084fc, #7c3aed 55%, #2563eb);
  color: #ffffff; font-weight: 800; font-size: 17px;
  border-radius: 999px; border: 1px solid rgba(255,255,255,0.55);
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.65),
              0 6px 16px rgba(124,58,237,0.55);
  padding: 8px 0;
}
#wave { font-family: "DejaVu Sans", sans-serif; color: #e9d5ff; font-size: 21px; font-weight: 700;
        text-shadow: 0 0 10px rgba(192,132,252,0.9); }
entry {
  background-image: linear-gradient(to bottom,
    rgba(255,255,255,0.16), rgba(255,255,255,0.06));
  color: #ffffff; caret-color: #c084fc; font-size: 16px; font-weight: 500;
  border: 1px solid rgba(255,255,255,0.22); border-radius: 999px;
  padding: 10px 18px;
  box-shadow: inset 0 1px 3px rgba(0,0,0,0.28),
              inset 0 -1px 0 rgba(255,255,255,0.18);
  transition: all 220ms ease;
}
entry placeholder { color: rgba(255,255,255,0.75); opacity: 1; }
entry:focus {
  border-color: rgba(216,180,254,0.85);
  box-shadow: inset 0 1px 3px rgba(0,0,0,0.25),
              0 0 0 3px rgba(168,85,247,0.28),
              0 0 22px rgba(168,85,247,0.35);
}
button {
  background-image: linear-gradient(to bottom,
    rgba(255,255,255,0.28), rgba(168,85,247,0.55));
  color: #ffffff; font-size: 15px; font-weight: 700;
  border: 1px solid rgba(255,255,255,0.40); border-radius: 999px;
  padding: 0; min-width: 44px; min-height: 44px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.60),
              0 6px 16px rgba(88,28,135,0.40);
  transition: all 180ms ease;
}
button:hover {
  background-image: linear-gradient(to bottom,
    rgba(255,255,255,0.40), rgba(192,132,252,0.72));
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.75),
              0 8px 22px rgba(168,85,247,0.55);
}
button:active { background-image: linear-gradient(to bottom,
    rgba(124,58,237,0.75), rgba(88,28,135,0.80)); }
button.pulse {
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.70),
              0 0 0 5px rgba(192,132,252,0.30),
              0 0 26px rgba(192,132,252,0.75);
}
#stop {
  background-image: linear-gradient(to bottom,
    rgba(255,255,255,0.30), rgba(220,38,38,0.62));
}
#stop:hover {
  background-image: linear-gradient(to bottom,
    rgba(255,255,255,0.42), rgba(248,113,113,0.78));
}
#status { color: rgba(237,233,255,0.92); font-size: 12.5px; font-weight: 600;
          text-shadow: 0 1px 6px rgba(0,0,0,0.55); }
"""

def set_state(kind, msg):
    try: STATE_FILE.write_text(f"{kind}|{msg}")
    except OSError: pass

def find_model():
    for base in MODEL_DIRS:
        if base.is_dir():
            for child in sorted(base.iterdir()):
                if (child / "am").is_dir(): return str(child)
    return None

def ease_out_back(t):
    """Springy overshoot easing for the entrance."""
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

def main():
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, Gdk, GLib

    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()))

    win = Gtk.Window(title="Jeeves Island")
    win.set_decorated(False)
    win.set_keep_above(True)
    win.set_skip_taskbar_hint(True)
    win.set_skip_pager_hint(True)
    win.set_resizable(False)
    win.set_app_paintable(True)
    screen = Gdk.Screen.get_default()
    visual = screen.get_rgba_visual() if screen else None
    if visual: win.set_visual(visual)
    win.set_default_size(620, 118)
    if screen:
        win.move(max(0, (screen.get_width() - 620) // 2), 10)

    def clear_bg(widget, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(1)  # cairo.OPERATOR_SOURCE
        cr.paint()
        return False
    win.connect("draw", clear_bg)

    css = Gtk.CssProvider(); css.load_from_data(CSS)
    Gtk.StyleContext.add_provider_for_screen(
        screen, css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    # Outer wrapper leaves room for the soft shadow; island pill inside.
    island = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
    island.set_name("island")
    island.set_margin_top(14); island.set_margin_bottom(14)

    row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
    avatar = Gtk.Label(label="J"); avatar.set_name("avatar")
    avatar.set_size_request(46, 46); avatar.set_valign(Gtk.Align.CENTER)
    wave = Gtk.Label(label="▮▮▮▮▮"); wave.set_name("wave")
    wave.set_size_request(62, -1)
    entry = Gtk.Entry()
    entry.set_placeholder_text("Listening… bolo ya type karo")
    entry.set_hexpand(True)
    mic_btn = Gtk.Button(label="🎤")
    stop_btn = Gtk.Button(label="■"); stop_btn.set_name("stop")
    for b in (mic_btn, stop_btn): b.set_size_request(46, 46)
    row.pack_start(avatar, False, False, 0)
    row.pack_start(wave, False, False, 0)
    row.pack_start(entry, True, True, 0)
    row.pack_start(mic_btn, False, False, 0)
    row.pack_start(stop_btn, False, False, 0)
    island.pack_start(row, False, False, 0)

    status = Gtk.Label(label="Listening…"); status.set_name("status")
    status.set_xalign(0.5); status.set_ellipsize(3)  # PANGO_ELLIPSIZE_END
    island.pack_start(status, False, False, 0)
    win.add(island)

    listening = {"on": True, "proc": None, "quitting": False}

    # --- smooth entrance: fade + pill expands with spring overshoot ---
    anim = {"t": 0.0}
    def entrance():
        anim["t"] += 1 / 22.0            # ~350 ms at 16 ms ticks
        t = min(anim["t"], 1.0)
        k = ease_out_back(t)
        win.set_opacity(min(1.0, t * 1.6))
        margin = max(8, int(86 - 68 * k))  # 86 -> 18 (overshoots slightly)
        island.set_margin_start(margin); island.set_margin_end(margin)
        return t < 1.0
    win.set_opacity(0.0)
    island.set_margin_start(86); island.set_margin_end(86)

    def quit_island(*_):
        if listening["quitting"]: return
        listening["quitting"] = True
        listening["on"] = False; engine_cancel()
        if listening["proc"]:
            try: listening["proc"].terminate()
            except Exception: pass
        set_state("reply", "Jeeves off")
        try: PID_FILE.unlink()
        except OSError: pass
        # quick fade-out, then quit
        fade = {"o": win.get_opacity()}
        def step():
            fade["o"] -= 0.16
            if fade["o"] <= 0:
                Gtk.main_quit(); return False
            win.set_opacity(fade["o"])
            m = island.get_margin_start() + 7
            island.set_margin_start(m); island.set_margin_end(m)
            return True
        GLib.timeout_add(16, step)

    def show(kind, msg):
        def _u():
            status.set_text(msg[:110]); return False
        GLib.idle_add(_u)
        set_state(kind, msg[:80])

    def run_command(text):
        text = (text or "").strip()
        if not text: return
        show("thinking", f"Doing: {text}")
        def work():
            def on_step(i,n,step,reply):
                show("thinking", f"Step {i}/{n}: {step}" + (f" → {reply}" if reply else ""))
            reply = engine_run(text, on_step=on_step)
            GLib.idle_add(lambda: (entry.set_text(""), False)[1])
            show("reply", reply)
        threading.Thread(target=work, daemon=True).start()

    def voice_loop():
        model_path = find_model()
        try:
            from vosk import Model, KaldiRecognizer, SetLogLevel
            SetLogLevel(-1)
        except Exception:
            model_path = None
        if not model_path:
            show("listening", "Type a command — voice model not installed (see README)")
            return
        import json
        model = Model(model_path)
        rec = KaldiRecognizer(model, 16000)
        show("listening", "Listening… say: open youtube / youtube kholo / time")
        while listening["on"]:
            proc = subprocess.Popen(
                ["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1", "-t", "raw"],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            listening["proc"] = proc
            try:
                while listening["on"]:
                    data = proc.stdout.read(4000)
                    if not data: break
                    if rec.AcceptWaveform(data):
                        text = json.loads(rec.Result()).get("text", "").strip()
                        if text:
                            GLib.idle_add(lambda t=text: (entry.set_text(t), False)[1])
                            run_command(text)
                    else:
                        partial = json.loads(rec.PartialResult()).get("partial", "")
                        if partial:
                            GLib.idle_add(lambda p=partial: (entry.set_text(p), False)[1])
            finally:
                try: proc.terminate()
                except Exception: pass

    # Animated equaliser bars + gentle mic glow pulse while active.
    def bars(heights):
        return "".join(f'<span size="{h*1100}">▮</span>' for h in heights)
    frames = [bars(h) for h in ([8,12,16,12,8],[10,16,20,16,10],
              [12,19,23,19,12],[10,16,20,16,10],[8,12,16,12,8],
              [9,14,18,14,9],[7,10,13,10,7],[9,14,18,14,9])]
    tick = {"i": 0}
    def animate():
        if not listening["on"]: return False
        wave.set_markup(frames[tick["i"] % len(frames)])
        ctx = mic_btn.get_style_context()
        if tick["i"] % 4 < 2: ctx.add_class("pulse")
        else: ctx.remove_class("pulse")
        tick["i"] += 1
        return True
    GLib.timeout_add(170, animate)

    entry.connect("activate", lambda e: run_command(e.get_text()))
    mic_btn.connect("clicked", lambda *_: show("listening", "Listening…"))
    stop_btn.connect("clicked", quit_island)
    win.connect("destroy", quit_island)
    def on_key(_w, event):
        if event.keyval == Gdk.KEY_Escape:
            quit_island(); return True
        return False
    win.connect("key-press-event", on_key)
    signal.signal(signal.SIGTERM, lambda *_: GLib.idle_add(quit_island))

    win.show_all()
    entry.grab_focus()
    GLib.timeout_add(16, entrance)
    set_state("listening", "Jeeves is listening…")
    threading.Thread(target=voice_loop, daemon=True).start()
    Gtk.main()

if __name__ == "__main__":
    main()
