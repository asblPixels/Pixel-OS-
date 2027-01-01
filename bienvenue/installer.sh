#!/bin/sh
# Installe l'accueil de Pixel OS : Pix explique les premiers réglages. À lancer après « bureau ».
# Retrait : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
ici=$(cd "$(dirname "$0")" && pwd)
nous=/usr/share/pixel-os

rm -rf /usr/local/bin/pixel-os-bienvenue "$nous/bienvenue" /usr/share/applications/pixel-os-bienvenue.desktop \
  /usr/local/sbin/pixel-os-pilotes /usr/local/sbin/pixel-os-bios /usr/local/sbin/pixel-os-repare /usr/share/applications/pixel-os-repare.desktop \
  /usr/local/bin/pixel-os-windows /usr/share/applications/pixel-os-windows.desktop \
  /etc/systemd/system/apt-daily-upgrade.service.d/pixel-os.conf /etc/tmpfiles.d/pixel-os-memoire.conf \
  /usr/share/polkit-1/actions/be.asblpixels.pixel-os.pilotes.policy /usr/share/polkit-1/actions/be.asblpixels.pixel-os.bios.policy /usr/share/polkit-1/actions/be.asblpixels.pixel-os.repare.policy
if [ "${1:-}" = --retirer ]; then
  rmdir --ignore-fail-on-non-empty "$nous" 2>/dev/null || true
  echo "Accueil retiré."
  exit 0
fi

[ "${1:-}" = --fichiers ] || DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-gi gir1.2-gtk-3.0 pciutils
install -m 755 "$ici/pixel-os-bienvenue" /usr/local/bin/pixel-os-bienvenue
install -m 755 "$ici/pixel-os-windows" /usr/local/bin/pixel-os-windows
install -D -m 755 "$ici/pixel-os-protection" /usr/local/sbin/pixel-os-protection
install -D -m 755 "$ici/pixel-os-pilotes" /usr/local/sbin/pixel-os-pilotes
install -D -m 755 "$ici/pixel-os-bios" /usr/local/sbin/pixel-os-bios
install -D -m 755 "$ici/pixel-os-repare" /usr/local/sbin/pixel-os-repare
# Un point de retour avant les correctifs de Debian, si la personne l'a demandé à Pix. Un échec ne les retarde pas.
mkdir -p /etc/systemd/system/apt-daily-upgrade.service.d
printf '[Service]\nExecStartPre=-/usr/local/sbin/pixel-os-protection avant\n' > /etc/systemd/system/apt-daily-upgrade.service.d/pixel-os.conf
# Mémoire pleine : le noyau garde ce qui a servi depuis une seconde, et ferme le programme le plus lourd plutôt que de figer l'ordinateur.
printf 'w /sys/kernel/mm/lru_gen/enabled - - - - y\nw /sys/kernel/mm/lru_gen/min_ttl_ms - - - - 1000\n' > /etc/tmpfiles.d/pixel-os-memoire.conf
[ ! -d /run/systemd/system ] || { systemctl daemon-reload; systemd-tmpfiles --create /etc/tmpfiles.d/pixel-os-memoire.conf || true; }
install -D -m 644 -t /usr/share/polkit-1/actions "$ici"/be.asblpixels.pixel-os.*.policy
mkdir -p "$nous"
cp -r "$ici/images" "$nous/bienvenue"
install -m 644 "$ici/../belgique/favoris.py" "$nous/bienvenue/favoris.py" # pixel-os-windows ajoute aussi des favoris à Brave
printf '[Desktop Entry]\nType=Application\nName=Premiers réglages\nComment=Pix vous explique les réglages\nExec=pixel-os-bienvenue\nIcon=start-here\nCategories=Settings;DesktopSettings;Qt;LXQt;\n' \
  > /usr/share/applications/pixel-os-bienvenue.desktop
printf '[Desktop Entry]\nType=Application\nName=Réparer mon ordinateur\nComment=Pix cherche ce qui ne va pas\nExec=pixel-os-bienvenue --etape Réparer\nIcon=applications-utilities\nKeywords=panne;internet;son;imprimante;dépannage;\nCategories=Settings;DesktopSettings;Qt;LXQt;\n' \
  > /usr/share/applications/pixel-os-repare.desktop
printf '[Desktop Entry]\nType=Application\nName=Récupérer depuis Windows\nComment=Pix copie vos documents et vos favoris\nExec=pixel-os-bienvenue --etape Windows\nIcon=preferences-system-windows\nKeywords=windows;documents;photos;favoris;copier;transfert;\nCategories=Settings;DesktopSettings;Qt;LXQt;\n' \
  > /usr/share/applications/pixel-os-windows.desktop
echo "Accueil installé : Pix se présentera à la prochaine connexion."
