#!/bin/sh
set -e; mkdir -p ~/.local/share/jeeves-desktop; cp -r jeeves.py jeeves_desktop ~/.local/share/jeeves-desktop/
printf '[Desktop Entry]\nName=Jeeves Desktop\nExec=python3 %s/.local/share/jeeves-desktop/jeeves.py\nType=Application\nCategories=Utility;\n' "$HOME" > ~/.local/share/applications/jeeves-desktop.desktop
echo "Installed. Run: python3 ~/.local/share/jeeves-desktop/jeeves.py"
