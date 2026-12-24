#!/bin/sh
# Jeeves Desktop installer (Linux/GNOME). Original code, MIT.
set -e
APP="$HOME/.local/share/jeeves-desktop"
mkdir -p "$APP" "$HOME/.local/bin" "$HOME/.local/share/applications"
cp -r jeeves.py jeeves_desktop "$APP/"
cp scripts/jeeves-toggle.sh "$HOME/.local/bin/jeeves-toggle"
chmod +x "$HOME/.local/bin/jeeves-toggle"
printf '[Desktop Entry]\nName=Jeeves Desktop\nExec=python3 %s/jeeves.py\nType=Application\nCategories=Utility;\n' "$APP" > "$HOME/.local/share/applications/jeeves-desktop.desktop"

# Offline voice (optional but recommended): Vosk in a venv that can also see
# system GTK, plus the small Indian-English model (~55 MB, runs only while
# the island is active).
if [ "$1" != "--no-voice" ]; then
  python3 -m venv --system-site-packages "$APP/venv"
  "$APP/venv/bin/pip" install -q vosk
  if [ ! -d "$APP/model" ]; then
    mkdir -p "$APP/model"
    curl -fsSL -o /tmp/vosk-model.zip https://alphacephei.com/vosk/models/vosk-model-small-en-in-0.4.zip
    unzip -qo /tmp/vosk-model.zip -d "$APP/model"
  fi
fi

# Super+Space toggles the island. GNOME uses Super+Space for input-source
# switching by default, so free it first (XF86Keyboard still switches).
if command -v gsettings >/dev/null; then
  gsettings set org.gnome.desktop.wm.keybindings switch-input-source "['XF86Keyboard']" || true
  BASE=/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings
  CURRENT=$(gsettings get org.gnome.settings-daemon.plugins.media-keys custom-keybindings)
  case "$CURRENT" in
    *jeeves-island*) ;;
    "@as []"|"[]") gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['$BASE/jeeves-island/']" ;;
    *) gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "$(echo "$CURRENT" | sed "s|]$|, '$BASE/jeeves-island/']|")" ;;
  esac
  gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$BASE/jeeves-island/ name 'Jeeves Island'
  gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$BASE/jeeves-island/ command "$HOME/.local/bin/jeeves-toggle"
  gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:$BASE/jeeves-island/ binding '<Super>space'
fi
echo "Installed. Press Super+Space: island appears + listens. Press again / Esc / stop: it disappears."
