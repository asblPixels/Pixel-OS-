#!/bin/sh
# Fabrique Pixel-Duo.deb : pixel-duo/debian/fabriquer.sh [dossier de sortie]. Même code, même fichier.
set -eu
version=0.1.0
sortie=$(cd "${1:-.}" && pwd)
cd "$(dirname "$0")"
SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}
export SOURCE_DATE_EPOCH
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp -r fichiers/. "$d"/
mkdir -p "$d/DEBIAN" "$d/usr/share/icons/hicolor/64x64/apps" "$d/usr/share/fonts/truetype/pixel-duo" "$d/usr/share/doc/pixel-duo"
cp ../assets/brand/pixel-duo-64.png "$d/usr/share/icons/hicolor/64x64/apps/pixel-duo.png"
cp ../assets/fonts/*.ttf "$d/usr/share/fonts/truetype/pixel-duo/"
cat ../LICENSE ../assets/fonts/OFL.txt > "$d/usr/share/doc/pixel-duo/copyright"
cat > "$d/DEBIAN/control" <<FIN2
Package: pixel-duo
Version: $version
Architecture: all
Maintainer: ASBL Pixel's <info@asblpixels.be>
Installed-Size: $(du -sk "$d/usr" | cut -f1)
Depends: python3 (>= 3.11), python3-gi, gir1.2-gtk-3.0, pkexec | policykit-1 (<< 0.105-32), polkitd | policykit-1, util-linux (>= 2.38), udev
Recommends: udisks2, ca-certificates
Section: admin
Priority: optional
Homepage: https://github.com/asblPixels/Pixel-OS-
Description: fabrique la clé USB de Pixel OS
 Pixel Duo télécharge la dernière version de Pixel OS, la contrôle, l'écrit sur
 une clé USB et relit la clé en entier. Elle démarre en ancien BIOS, en UEFI et
 avec Secure Boot. Accepte aussi une autre image de clé USB.
FIN2
chmod -R u=rwX,go=rX "$d"
find "$d" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
dpkg-deb --root-owner-group --threads-max=1 -Zxz --build "$d" "$sortie/Pixel-Duo.deb"
