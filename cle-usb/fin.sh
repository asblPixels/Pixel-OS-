#!/bin/sh
# Lancé par l'installateur Debian à la fin : pose Pixel OS en affichant l'étape en cours.
set -e
. /usr/share/debconf/confmodule
cp -r /cdrom/pixel-os /target/opt/

etape() { # numéro, module, texte
  printf 'Template: pixel-os/%s\nType: text\nDescription: Pixel OS, étape %s sur 5 : %s\n' "$2" "$1" "$3" > /tmp/pixel-os.templates
  debconf-loadtemplate pixel-os /tmp/pixel-os.templates || true
  db_progress INFO "pixel-os/$2" || true
  in-target sh "/opt/pixel-os/$2/installer.sh"
}
etape 1 systeme "mises à jour, pilotes et codecs. Plusieurs minutes…"
etape 2 bureau "le bureau et ses logiciels. Plusieurs minutes…"
etape 3 plume "Plume, pour vos documents…"
etape 4 infos "l'aide et les contacts…"
etape 5 plymouth "l'écran de démarrage avec Pix…"
