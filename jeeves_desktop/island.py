#!/usr/bin/env python3
"""Jeeves Island — original Dynamic-Island-style floating voice bar (Linux/GTK3).

Press Super+Space: island appears and starts listening (offline Vosk if the
small model is installed, typing always works). Press Super+Space again, Esc,
or the stop button: island disappears and listening stops completely.
Inspired by the floating-bar idea in open Skydive alternatives; all code here
is original to Jeeves Desktop.
"""
import os, signal, subprocess, sys, threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jeeves_desktop.actions import handle

PID_FILE = Path.home() / ".cache/jeeves-desktop/island.pid"
STATE_FILE = Path.home() / ".jeeves-state"
MODEL_DIRS = [Path.home() / ".local/share/jeeves-desktop/model"]

def set_state(kind, msg):
    try: STATE_FILE.write_text(f"{kind}|{msg}")
    except OSError: pass

def find_model():
    for base in MODEL_DIRS:
        if base.is_dir():
            for child in sorted(base.iterdir()):
                if (child / "am").is_dir(): return str(child)
    return None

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
    win.set_default_size(560, 92)
    win.set_resizable(False)
    # Best effort top-centre (X11 honours this; Wayland centres the window).
    screen = Gdk.Screen.get_default()
    if screen:
        win.move(max(0, (screen.get_width() - 560) // 2), 12)

    css = Gtk.CssProvider()
    css.load_from_data(b"""
    window { background: rgba(10,10,16,0.96); border-radius: 46px;
             border: 1px solid rgba(168,85,247,0.65); }
    label { color: #ffffff; font-size: 15px; }
    #status { color: #c4b5fd; font-size: 13px; }
    #wave { color: #a855f7; font-size: 18px; }
    entry { background: rgba(255,255,255,0.10); color: #ffffff;
            border: none; border-radius: 24px; padding: 10px 16px;
            font-size: 16px; caret-color: #a855f7; }
    button { background: rgba(168,85,247,0.90); color: #ffffff;
             border: none; border-radius: 24px; padding: 8px 14px;
             font-size: 15px; }
    button:hover { background: rgba(192,132,252,0.95); }
    #stop { background: rgba(220,38,38,0.90); }
    """)
    Gtk.StyleContext.add_provider_for_screen(
        screen, css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
    box.set_margin_top(14); box.set_margin_bottom(14)
    box.set_margin_start(20); box.set_margin_end(20)
    wave = Gtk.Label(label="●"); wave.set_name("wave")
    entry = Gtk.Entry()
    entry.set_placeholder_text("Listening… bolo ya type karo")
    entry.set_hexpand(True)
    mic_btn = Gtk.Button(label="🎤")
    stop_btn = Gtk.Button(label="■"); stop_btn.set_name("stop")
    box.pack_start(wave, False, False, 0)
    box.pack_start(entry, True, True, 0)
    box.pack_start(mic_btn, False, False, 0)
    box.pack_start(stop_btn, False, False, 0)

    outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
    outer.pack_start(box, False, False, 0)
    status = Gtk.Label(label=""); status.set_name("status")
    status.set_xalign(0.5)
    outer.pack_start(status, False, False, 0)
    win.add(outer)

    listening = {"on": True, "proc": None}

    def quit_island(*_):
        listening["on"] = False
        if listening["proc"]:
            try: listening["proc"].terminate()
            except Exception: pass
        set_state("reply", "Jeeves off")
        try: PID_FILE.unlink()
        except OSError: pass
        Gtk.main_quit()

    def show(kind, msg):
        def _u():
            status.set_text(msg[:110])
            return False
        GLib.idle_add(_u)
        set_state(kind, msg[:80])

    def run_command(text):
        text = (text or "").strip()
        if not text: return
        show("thinking", f"Doing: {text}")
        def work():
            reply = handle(text)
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

    # Animated wave dot while active.
    frames = ["●○○", "○●○", "○○●", "○●○"]
    tick = {"i": 0}
    def animate():
        if not listening["on"]: return False
        wave.set_text(frames[tick["i"] % len(frames)]); tick["i"] += 1
        return True
    GLib.timeout_add(280, animate)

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
    set_state("listening", "Jeeves is listening…")
    threading.Thread(target=voice_loop, daemon=True).start()
    Gtk.main()

if __name__ == "__main__":
    main()
