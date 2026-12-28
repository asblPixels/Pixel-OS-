#!/bin/sh
# Installe l'écran de démarrage Pixel OS sur Debian 13.
# --fichiers : sans paquets, pour les mises à jour (maj/).
# Retour à l'écran d'origine : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
cible=/usr/share/plymouth/themes/pixel-os
reglage=/etc/default/grub.d/pixel-os.cfg

if [ "${1:-}" = --retirer ]; then
  [ ! -d "$cible" ] || plymouth-set-default-theme --reset
  rm -rf "$cible" "$reglage"
else
  [ "${1:-}" = --fichiers ] || apt-get install -y plymouth plymouth-themes plymouth-label
  mkdir -p "$cible" "${reglage%/*}"
  cp "$(dirname "$0")"/pixel-os/* "$cible"/
  # Sans « splash », Debian n'affiche pas d'écran de démarrage.
  echo 'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT quiet splash"' > "$reglage"
  plymouth-set-default-theme pixel-os
fi
update-initramfs -u
if command -v update-grub >/dev/null; then update-grub; fi
echo "Terminé. Redémarrez pour voir le résultat."
