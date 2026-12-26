#!/bin/sh
# Installe les logiciels d'office de liste.txt, et la liste à cocher « Ajouter des logiciels ».
# Retirer la liste (les logiciels restent) : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive
ici=$(cd "$(dirname "$0")" && pwd)
commande=/usr/local/bin/pixel-os-logiciels
liste=/usr/share/pixel-os/logiciels.txt
lanceur=/usr/share/applications/pixel-os-logiciels.desktop

if [ "${1:-}" = --retirer ]; then
  rm -f "$commande" "$liste" "$lanceur"
  rmdir --ignore-fail-on-non-empty /usr/share/pixel-os 2>/dev/null || true
  echo "Liste retirée. Les logiciels installés restent."
  exit 0
fi

# Sans les paquets « recommandés » : ils ajouteraient des morceaux d'autres bureaux.
# shellcheck disable=SC2046 # plusieurs paquets
apt-get install -y --no-install-recommends zenity whiptail pkexec $(awk -F'|' '$2 == "oui" { print $6 }' "$ici/liste.txt")
install -D -m 755 "$ici/pixel-os-logiciels" "$commande"
install -D -m 644 "$ici/liste.txt" "$liste"
printf '[Desktop Entry]\nType=Application\nName=Ajouter des logiciels\nComment=Cocher des logiciels dans une liste et les installer\nExec=pixel-os-logiciels\nIcon=system-software-install\nCategories=System;Settings;Qt;LXQt;\n' > "$lanceur"
echo "Logiciels prêts."
