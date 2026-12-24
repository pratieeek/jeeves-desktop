#!/bin/sh
# Toggle Jeeves Island: press once = appear + listen, again = disappear + stop.
PID_FILE="$HOME/.cache/jeeves-desktop/island.pid"
APP_DIR="$HOME/.local/share/jeeves-desktop"
if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE" 2>/dev/null)" 2>/dev/null; then
  kill "$(cat "$PID_FILE")" 2>/dev/null
  rm -f "$PID_FILE"
  echo "reply|Jeeves off" > "$HOME/.jeeves-state"
  exit 0
fi
PY="$APP_DIR/venv/bin/python"
[ -x "$PY" ] || PY=python3
# Vosk venv has no GTK; system python has GTK. Prefer a python with both,
# else system python (typing works, voice needs the model + vosk importable).
if ! "$PY" -c "import gi" 2>/dev/null; then PY=python3; fi
cd "$APP_DIR" || exit 1
nohup "$PY" -m jeeves_desktop.island >/tmp/jeeves-island.log 2>&1 &
echo "listening|Jeeves is listening…" > "$HOME/.jeeves-state"
