#!/bin/sh
# Installe Plume, la suite bureautique de Pixel's ASBL, sur Debian 13.
# Sans Internet : déposer le fichier plume_…_amd64.deb à côté de ce script.
# Retrait : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive

# Pour changer de version : ces deux lignes (somme dans SHA256SUMS.txt de la release).
version=10.1.0
somme=107ba906f545b6c41138f6ae1fad1c3512a13482e34463283da00581519757a6

deb=plume_${version}_amd64.deb
lanceur=/usr/local/share/applications/plume.desktop
# Lu avant mimeapps.list dans une session LXQt ; aucun paquet Debian ne le fournit,
# et le choix de l'utilisateur (~/.config) reste prioritaire. On n'y touche que nos lignes.
defauts=/etc/xdg/lxqt-mimeapps.list

if [ -f "$defauts" ]; then sed -i '/=plume\.desktop$/d' "$defauts"; fi

if [ "${1:-}" = --retirer ]; then
  rm -f "$lanceur"
  # Ne laisse pas un fichier réduit à son titre.
  if [ -f "$defauts" ] && ! grep -qvxF '[Default Applications]' "$defauts"; then rm "$defauts"; fi
  if dpkg-query -W plume >/dev/null 2>&1; then apt-get purge -y plume; fi
  echo "Plume est retiré. Les documents ne sont pas touchés."
  exit 0
fi

installee=$(dpkg-query -W -f='${db:Status-Abbrev}${Version}' plume 2>/dev/null | sed -n 's/^ii //p')
if ! dpkg --compare-versions "$installee" ge "$version"; then
  # /var/tmp : /tmp est en mémoire vive sur Debian 13, et le fichier pèse 280 Mo.
  tmp=$(mktemp -d /var/tmp/plume.XXXXXX)
  trap 'rm -rf "$tmp"' EXIT
  chmod 755 "$tmp"
  if [ -f "$(dirname "$0")/$deb" ]; then
    cp "$(dirname "$0")/$deb" "$tmp/"
  else
    apt-get install -y ca-certificates curl
    curl -fL --retry 3 -o "$tmp/$deb" \
      "https://github.com/asblPixels/Plume/releases/download/v$version/$deb"
  fi
  echo "$somme  $tmp/$deb" | sha256sum -c - ||
    { echo "Fichier abîmé ou modifié : Plume n'est pas installé." >&2; exit 1; }
  apt-get install -y "$tmp/$deb"
fi

# Au double-clic, le gestionnaire de fichiers de LXQt transmet file:///… au lanceur du paquet (%U) ;
# Plume 10.1.0 ne le comprend pas et ouvre son accueil. Cette copie, prioritaire, demande un chemin (%F).
mkdir -p "${lanceur%/*}" "${defauts%/*}"
sed 's/%U/%F/' /usr/share/applications/plume.desktop > "$lanceur"

grep -qxF '[Default Applications]' "$defauts" 2>/dev/null || echo '[Default Applications]' >> "$defauts"
# Dans l'ordre : .docx, .doc, .odt, .rtf (deux noms), .txt.
# Pas le PDF : si Plume 10.1.0 est fermé, un PDF le laisse bloqué sur son logo, qui cache
# la question « Ouvrir le PDF ». Ajouter application/pdf quand Plume sera corrigé.
for type in \
  application/vnd.openxmlformats-officedocument.wordprocessingml.document \
  application/msword application/vnd.oasis.opendocument.text \
  application/rtf text/rtf text/plain
do
  sed -i "/^\[Default Applications\]\$/a $type=plume.desktop" "$defauts"
done
echo "Plume est installé."
