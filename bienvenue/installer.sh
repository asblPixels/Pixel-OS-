#!/bin/sh
# Installe l'accueil de Pixel OS : Pix explique les premiers réglages. À lancer après « bureau ».
# Retrait : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
ici=$(cd "$(dirname "$0")" && pwd)
nous=/usr/share/pixel-os

rm -rf /usr/local/bin/pixel-os-bienvenue "$nous/bienvenue" /usr/share/applications/pixel-os-bienvenue.desktop \
  /usr/local/sbin/pixel-os-pilotes /usr/share/polkit-1/actions/be.asblpixels.pixel-os.pilotes.policy
if [ "${1:-}" = --retirer ]; then
  rmdir --ignore-fail-on-non-empty "$nous" 2>/dev/null || true
  echo "Accueil retiré."
  exit 0
fi

[ "${1:-}" = --fichiers ] || DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-gi gir1.2-gtk-3.0 pciutils
install -m 755 "$ici/pixel-os-bienvenue" /usr/local/bin/pixel-os-bienvenue
install -D -m 755 "$ici/pixel-os-protection" /usr/local/sbin/pixel-os-protection
install -D -m 755 "$ici/pixel-os-pilotes" /usr/local/sbin/pixel-os-pilotes
install -D -m 644 -t /usr/share/polkit-1/actions "$ici"/be.asblpixels.pixel-os.*.policy
mkdir -p "$nous"
cp -r "$ici/images" "$nous/bienvenue"
printf '[Desktop Entry]\nType=Application\nName=Premiers réglages\nComment=Pix vous explique les réglages\nExec=pixel-os-bienvenue\nIcon=start-here\nCategories=Settings;DesktopSettings;Qt;LXQt;\n' \
  > /usr/share/applications/pixel-os-bienvenue.desktop
echo "Accueil installé : Pix se présentera à la prochaine connexion."
