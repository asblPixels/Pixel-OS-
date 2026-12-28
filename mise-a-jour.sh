#!/bin/sh
# Met à jour un ordinateur où Pixel OS est déjà installé, sans rien effacer.
# Lancé par maj/lanceur.sh, avec des fenêtres. Dépannage à la main : curl -fsSL <ce fichier> | sudo sh
set -eu
# Dans une fonction : un téléchargement coupé en route ne lance rien.
mise_a_jour() {
  [ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
  [ -d /usr/share/pixel-os ] || { echo "Pixel OS n'est pas installé ici. Rien n'a été modifié." >&2; exit 1; }
  ! pgrep -x brave >/dev/null || { echo "Fermez Brave, puis relancez. Rien n'a été modifié." >&2; exit 1; }
  d=$(mktemp -d)
  chmod 755 "$d" # apt et les comptes doivent pouvoir y lire
  trap 'rm -rf "$d"' EXIT
  echo "== Téléchargement =="
  curl -fsSL --retry 3 -o "$d/pixel-os.tar.gz" https://codeload.github.com/asblPixels/Pixel-OS-/tar.gz/refs/heads/main
  mkdir "$d/source"
  tar -xzf "$d/pixel-os.tar.gz" -C "$d/source" --strip-components=1
  echo "== Belgique : carte d'identité, signature et favoris =="
  # Déjà là : seuls les favoris sont revus, sans dépendre des dépôts.
  if dpkg -s eid-mw >/dev/null 2>&1; then sh "$d/source/belgique/installer.sh" --fichiers; else sh "$d/source/belgique/installer.sh"; fi
  echo "== Mises à jour automatiques de Plume et de l'habillage =="
  mkdir -p /opt/pixel-os
  # Pour que « installer.sh --retirer » connaisse aussi ces étapes
  cp -r "$d/source/installer.sh" "$d/source/belgique" "$d/source/maj" "$d/source/plume" /opt/pixel-os/
  sh "$d/source/maj/installer.sh"
  systemctl daemon-reload
  systemctl start pixel-os-maj.timer
  sh "$d/source/maj/prepare"
  touch /var/lib/pixel-os/maj/tout-de-suite  # poser maintenant, sans attendre un redémarrage
  /usr/local/sbin/pixel-os-maj || echo "Plume se mettra à jour plus tard, toute seule."
  echo "Pixel OS est à jour, sans redémarrer. Le bureau se rafraîchit dans quelques secondes."
}
mise_a_jour
