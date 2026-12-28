#!/bin/sh
# Belgique : lecture de la carte d'identité (eID), connexion et signature dans Brave, favoris officiels.
# Retirer (les favoris restent) : sudo ./installer.sh --retirer
# --fichiers : les favoris seulement, pour les mises à jour (maj/). Ni paquet, ni Internet.
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive
ici=$(cd "$(dirname "$0")" && pwd)
maj=/etc/apt/apt.conf.d/52pixel-os-belgique
extension=/usr/share/chromium/extensions/pencgnkbgaekikmiahiaakjdgaibiipp.json # BeIDConnect ; Brave lit ce dossier
lanceur=/usr/share/pixel-os/applications/eid-viewer.desktop
modele=/etc/skel/.config/BraveSoftware
# Une mise à jour automatique peut être en cours : on l'attend.
sans=/var/lib/pixel-os/sans-belgique # retirés exprès : les mises à jour ne les ramènent pas
apt() { apt-get -o DPkg::Lock::Timeout=600 "$@"; }

if [ "${1:-}" = --retirer ]; then
  apt purge -y eid-mw eid-viewer beidconnect libbeidpkcs11-0 libbeidpkcs11-bin libeidviewer0 beid-mozilla-webext beid-mozilla-extension eid-archive
  rm -f "$maj" "$extension" "$lanceur" "$modele/Brave-Browser/pixel-os-favoris" "$modele/Brave-Browser/Default/Bookmarks"
  mkdir -p "${sans%/*}"
  touch "$sans"
  echo "Outils belges retirés. Les favoris restent."
  exit 0
fi

comptes() { # nom et dossier de chaque compte
  getent passwd | while IFS=: read -r nom _ uid _ _ maison _; do
    if [ "$uid" -ge 1000 ] && [ "$uid" -lt 60000 ] && [ -d "$maison" ]; then echo "$nom $maison"; fi
  done
}
favoris() { # les futurs comptes, puis ceux qui existent
  python3 "$ici/favoris.py" "$ici/favoris.txt" /etc/skel
  chmod -R go+rX "$modele"
  comptes | while read -r nom maison; do runuser -u "$nom" -- python3 - "$ici/favoris.txt" "$maison" < "$ici/favoris.py"; done
}
raccourci() { # l'habillage efface ce dossier à chaque mise à jour : à refaire après lui
  [ -f /usr/share/applications/eid-viewer.desktop ] || return 0
  mkdir -p "${lanceur%/*}"
  sed -E -e '/^(Generic)?Name(\[|=)/d' -e "s/^\[Desktop Entry\]\$/&\nName=Carte d'identité (eID)/" /usr/share/applications/eid-viewer.desktop > "$lanceur"
}
if [ "${1:-}" = --fichiers ]; then
  [ -e "$sans" ] || raccourci
  # Un Brave ouvert réécrirait ses favoris par-dessus.
  if [ -e "$sans" ] || pgrep -x brave >/dev/null; then exit 0; fi
  favoris
  exit 0
fi
rm -f "$sans"

# Le dépôt officiel de l'État. Notre copie de sa clé ne sert qu'à vérifier son paquet « eid-archive », qui prend la suite.
if ! dpkg -s eid-archive >/dev/null 2>&1; then
  amorce=/etc/apt/sources.list.d/pixel-os-eid.sources
  trap 'rm -f "$amorce"' EXIT
  printf 'Types: deb\nURIs: https://files.eid.belgium.be/debian\nSuites: trixie\nComponents: main\nSigned-By: %s\n' "$ici/eid.gpg" > "$amorce"
  chmod 644 "$ici/eid.gpg"
  apt update
  apt install -y --no-install-recommends eid-archive
  rm -f "$amorce"
fi
apt update
apt install -y --no-install-recommends eid-mw eid-viewer libccid libacsccid1 pinentry-qt "$ici/beidconnect.deb"
echo 'Unattended-Upgrade::Origins-Pattern:: "origin=BOSA";' > "$maj"

mkdir -p "${extension%/*}"
echo '{ "external_update_url": "https://clients2.google.com/service/update2/crx" }' > "$extension"
raccourci

favoris
comptes | while read -r nom maison; do
  runuser -u "$nom" -- env HOME="$maison" beid-update-nssdb </dev/null >/dev/null 2>&1 # il affiche des erreurs sans gravité
  grep -q beidpkcs11 "$maison/.pki/nssdb/pkcs11.txt" || { echo "La carte d'identité n'a pas pu être reliée à Brave pour $nom." >&2; exit 1; }
done
echo "Outils belges prêts."
