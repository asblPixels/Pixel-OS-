#!/bin/sh
# Page « À propos » : aide, coordonnées et mentions légales. --retirer pour l'enlever.
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
cd "$(dirname "$0")"
page=/usr/share/pixel-os/a-propos.html
menu=/usr/share/applications/pixel-os-a-propos.desktop
if [ "${1:-}" = --retirer ]; then rm -f "$page" "$menu"; exit 0; fi
[ "${1:-}" = --fichiers ] || apt-get install -y xdg-utils
install -Dm644 a-propos.html "$page"
install -Dm644 pixel-os-a-propos.desktop "$menu"
