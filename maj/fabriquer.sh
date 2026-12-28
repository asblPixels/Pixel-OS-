#!/bin/sh
# Fabrique Pixel-OS-mise-a-jour.deb : la version où se trouve ce script, en un seul fichier, sans Internet.
# Installé, il la met de côté (maj/prepare) ; elle se pose au prochain allumage. Pour tout Pixel OS à partir de la 0.9.4.
#   maj/fabriquer.sh [dossier de sortie]     Même code, même fichier : la date est celle du dernier commit.
set -eu
sortie=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")/.."
version=$(cat version)
SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}
export SOURCE_DATE_EPOCH
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
chez=/usr/lib/pixel-os-mise-a-jour
mkdir -p "$d/DEBIAN" "$d$chez"
# Mêmes dossiers que maj/prepare
cp -r installer.sh LICENSE version systeme logiciels bureau belgique bienvenue plume infos maj plymouth "$d$chez"/
rm -f "$d$chez"/plume/*.deb
find "$d$chez" -name __pycache__ -prune -exec rm -rf {} +

cat > "$d/DEBIAN/control" <<FIN2
Package: pixel-os-mise-a-jour
Version: $version
Architecture: all
Maintainer: ASBL Pixel's <infos@asblpixels.be>
Installed-Size: $(find "$d$chez" -type f -printf '%s\n' | awk '{ t += $1 } END { print int(t / 1024) }')
Section: misc
Priority: optional
Homepage: https://github.com/asblPixels/Pixel-OS-
Description: Mise à jour de Pixel OS
 Met à jour un ordinateur où Pixel OS est déjà installé, sans Internet.
 Vos fichiers et vos réglages ne changent pas.
 La nouvelle version se pose au prochain allumage.
FIN2

cat > "$d/DEBIAN/preinst" <<'FIN2'
#!/bin/sh
set -e
[ -d /usr/share/pixel-os ] || { echo "Pixel OS n'est pas installé ici. Rien n'a été modifié." >&2; exit 1; }
[ ! -e /var/lib/pixel-os/maj/verrou ] || flock -w 60 /var/lib/pixel-os/maj/verrou true ||
  { echo "Une autre mise à jour est en cours. Réessayez dans quelques minutes." >&2; exit 1; }
FIN2

# Ni apt ni dpkg là-dedans : l'installation en cours les occupe.
cat > "$d/DEBIAN/postinst" <<'FIN2'
#!/bin/sh
set -e
[ "$1" = configure ] || exit 0
ici=/usr/lib/pixel-os-mise-a-jour
attente=/var/lib/pixel-os/maj
lis() { cat "$1" 2>/dev/null || echo 0; }
mkdir -p "$attente" /opt/pixel-os
exec 9> "$attente/verrou"
flock -w 60 9 || { echo "Une autre mise à jour est en cours. Réessayez dans quelques minutes." >&2; exit 1; }
connue=$(lis /opt/pixel-os/version)
if [ -e "$attente/pret" ] && dpkg --compare-versions "$(lis "$attente/source/version")" gt "$connue"; then connue=$(lis "$attente/source/version"); fi
if dpkg --compare-versions "$(cat "$ici/version")" gt "$connue"; then
  # Avant la 0.9.6, rien ne posait l'habillage à l'allumage. Ensuite, on ne rallume pas ce que l'utilisateur a coupé.
  if [ ! -x /usr/local/sbin/pixel-os-maj ]; then
    sh "$ici/maj/installer.sh"
    neuf=oui
  fi
  sh "$ici/maj/prepare" 9>&-
else
  echo "Cet ordinateur a déjà Pixel OS $connue, aussi récent ou plus. Rien à faire."
fi
exec 9>&-
if [ -d /run/systemd/system ] && [ "${neuf:-}" = oui ]; then
  systemctl daemon-reload
  systemctl start pixel-os-maj.timer
fi
FIN2
# Le retrait n'a rien à défaire : la version préparée ou posée vit hors du paquet.

chmod -R u=rwX,go=rX "$d"
chmod 755 "$d/DEBIAN/preinst" "$d/DEBIAN/postinst"
find "$d" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
dpkg-deb --root-owner-group --threads-max=1 -Zxz --build "$d" "$sortie/Pixel-OS-mise-a-jour.deb"
