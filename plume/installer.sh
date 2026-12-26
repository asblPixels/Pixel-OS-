#!/bin/sh
# Installe Plume, la suite bureautique de Pixel's ASBL, sur Debian 13.
# Sans Internet : déposer le fichier plume_…_amd64.deb à côté de ce script.
# Retrait : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive

# Pour changer de version : ces deux lignes (somme dans SHA256SUMS.txt de la release).
# La mise à jour automatique (maj/) y met la dernière version publiée.
version=${PLUME_VERSION:-10.2.2}
somme=${PLUME_SOMME:-9b8d6302d54b762f3e734d5d1bde3717fa043025f2fa53d53c0e53b95c7b1b8e}

deb=plume_${version}_amd64.deb
# Lu avant mimeapps.list dans une session LXQt ; aucun paquet Debian ne le fournit,
# et le choix de l'utilisateur (~/.config) reste prioritaire. On n'y touche que nos lignes.
defauts=/etc/xdg/lxqt-mimeapps.list

# Lanceur corrigé que posaient nos versions avec Plume 10.1.0, devenu inutile.
rm -f /usr/local/share/applications/plume.desktop
if [ -f "$defauts" ]; then sed -i '/=plume\.desktop$/d' "$defauts"; fi

if [ "${1:-}" = --retirer ]; then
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
# Le paquet annonce « Plume », la fenêtre s'appelle « plume » : sans cela, le dock montre deux icônes.
sed -i 's/^StartupWMClass=.*/StartupWMClass=plume/' /usr/share/applications/plume.desktop
dpkg-trigger --by-package=plume /usr/share/applications
dpkg --triggers-only --pending

mkdir -p "${defauts%/*}"
grep -qxF '[Default Applications]' "$defauts" 2>/dev/null || echo '[Default Applications]' >> "$defauts"
# Dans l'ordre : .docx, .doc, .odt, .rtf (deux noms), .txt, .pdf.
for type in \
  application/vnd.openxmlformats-officedocument.wordprocessingml.document \
  application/msword application/vnd.oasis.opendocument.text \
  application/rtf text/rtf text/plain application/pdf
do
  sed -i "/^\[Default Applications\]\$/a $type=plume.desktop" "$defauts"
done
echo "Plume est installé."
