#!/bin/sh
# Installe Pixel OS sur une Debian 13 (64 bits) neuve : sudo ./installer.sh
# Tout retirer : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
[ "$(. /etc/os-release; echo "$ID$VERSION_ID")" = debian13 ] && [ "$(dpkg --print-architecture)" = amd64 ] ||
  { echo "Pixel OS demande Debian 13 en 64 bits. Rien n'a été modifié." >&2; exit 1; }
cd "$(dirname "$0")"

modules="systeme logiciels bureau belgique bienvenue plume infos maj plymouth"
[ "${1:-}" != --retirer ] || modules="plymouth maj infos plume bienvenue belgique bureau logiciels systeme"
for m in $modules; do
  echo "== Pixel OS : $m =="
  "./$m/installer.sh" "$@" || { echo "Arrêt pendant « $m ». Corrigez puis relancez : les étapes faites peuvent être refaites sans risque." >&2; exit 1; }
done
[ "${1:-}" = --retirer ] && echo "Pixel OS est retiré. Redémarrez l'ordinateur." || echo "Pixel OS est prêt. Redémarrez l'ordinateur."
