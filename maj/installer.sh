#!/bin/sh
# Installe les mises à jour automatiques de Plume et de l'habillage.
# Retrait : sudo ./installer.sh --retirer. Les couper seulement : sudo systemctl disable --now pixel-os-maj.timer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
ici=$(cd "$(dirname "$0")" && pwd)
commande=/usr/local/sbin/pixel-os-maj
unites=/etc/systemd/system

if [ "${1:-}" = --retirer ]; then
  systemctl disable --now pixel-os-maj.timer pixel-os-habillage.service 2>/dev/null || true
  rm -rf "$commande" "$unites/pixel-os-maj.service" "$unites/pixel-os-maj.timer" "$unites/pixel-os-habillage.service" /var/lib/pixel-os/maj
  echo "Mises à jour automatiques de Plume et de l'habillage retirées."
  exit 0
fi

install -D -m 755 "$ici/pixel-os-maj" "$commande"
install -m 644 "$ici"/pixel-os-maj.service "$ici"/pixel-os-maj.timer "$ici"/pixel-os-habillage.service "$unites"/
# À une mise à jour, on ne rallume pas ce que l'utilisateur a coupé.
[ "${1:-}" = --fichiers ] || systemctl enable pixel-os-maj.timer pixel-os-habillage.service
echo "Mises à jour automatiques prêtes."
