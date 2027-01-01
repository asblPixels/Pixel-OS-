#!/bin/sh
# Installe les mises à jour automatiques de Plume et de l'habillage.
# Retrait : sudo ./installer.sh --retirer. Les couper seulement : sudo systemctl disable --now pixel-os-maj.timer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
ici=$(cd "$(dirname "$0")" && pwd)
commande=/usr/local/sbin/pixel-os-maj
unites=/etc/systemd/system
regle=/usr/share/polkit-1/actions/be.asblpixels.pixel-os.maj.policy
lanceur=/usr/share/applications/pixel-os-maj.desktop
demarrage=/usr/local/sbin/pixel-os-demarrage

if [ "${1:-}" = --retirer ]; then
  systemctl disable --now pixel-os-maj.timer pixel-os-habillage.service 2>/dev/null || true
  rm -rf "$commande" "$unites/pixel-os-maj.service" "$unites/pixel-os-maj.timer" "$unites/pixel-os-habillage.service" "$regle" "$lanceur" /var/lib/pixel-os/maj \
    "$demarrage" /usr/share/pixel-os-demarrage
  echo "Mises à jour automatiques de Plume et de l'habillage retirées."
  exit 0
fi

install -D -m 755 "$ici/pixel-os-maj" "$commande"
install -m 644 "$ici"/pixel-os-maj.service "$ici"/pixel-os-maj.timer "$ici"/pixel-os-habillage.service "$unites"/
# La fenêtre « Mises à jour » des Réglages, et le bouton de Pix. Sans mot de passe : il ne fait que ce qui se fait déjà seul chaque jour.
install -D -m 644 "$ici/${regle##*/}" "$regle"
mkdir -p "${lanceur%/*}"
printf '[Desktop Entry]\nType=Application\nName=Mises à jour\nComment=Voir s’il y a des nouveautés\nExec=pixel-os-ecran maj\nTryExec=pixel-os-ecran\nIcon=system-software-update\nCategories=Settings;DesktopSettings;Qt;LXQt;\n' > "$lanceur"
# La liste des logiciels à ajouter suit les mises à jour. Ici, car la version déjà installée ne connaît pas encore ce module.
[ "${1:-}" != --fichiers ] || sh "$ici/../logiciels/installer.sh" --fichiers
# Les autres systèmes du PC dans le menu de démarrage. Pendant la fabrication de la clé, le PC n'est pas le bon.
install -m 755 "$ici/pixel-os-demarrage" "$demarrage"
install -D -m 644 -t /usr/share/pixel-os-demarrage "$ici/menu/choix.png" "$ici/menu/choix.txt"
[ ! -d /run/systemd/system ] || timeout 120 "$demarrage" || echo "Menu de démarrage inchangé." >&2
# À une mise à jour, on ne rallume pas ce que l'utilisateur a coupé.
[ "${1:-}" = --fichiers ] || systemctl enable pixel-os-maj.timer pixel-os-habillage.service
echo "Mises à jour automatiques prêtes."
