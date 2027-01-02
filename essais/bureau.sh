#!/bin/sh
# Un vrai bureau Pixel OS sur un écran virtuel, pour voir un changement sans PC virtuel. Conteneur jetable seulement, en root.
#   essais/bureau.sh pose                   installe l'habillage du dépôt dans ce conteneur
#   essais/bureau.sh ouvre [1366x768]       ouvre la session (une seule à la fois : pixel-os arrête les modules par nom)
#   essais/bureau.sh dans COMMANDE…         lance une commande dans la session, par exemple : pixel-os apparence givre
#   essais/bureau.sh photo image.png        photographie l'écran
#   essais/bureau.sh ferme
# Paquets Ubuntu : xvfb xfwm4 lxqt-panel lxqt-session lxqt-globalkeys pcmanfm-qt plank picom rofi papirus-icon-theme
#   python3-gi-cairo gir1.2-gtk-3.0 imagemagick xdotool wmctrl
# Pièges : picom d'Ubuntu (v10) refuse nos règles, prendre celui de Debian 13 et libconfig11 ; /etc/gtk-3.0/settings.ini
#   d'Ubuntu rend des icônes blanches, l'écarter ; Qt 5 affiche mal les accents de la barre, Debian non.
#   Onboard d'Ubuntu 24.04 plante au premier clic (corrigé dans Debian 13) : gsettings set org.onboard.keyboard input-event-source GTK
set -eu
ici=$(cd "$(dirname "$0")/.." && pwd)
base=${BANC:-/tmp/pixel-os-banc}
geste=${1:-}; [ $# = 0 ] || shift
session() {
  export HOME="$base/maison" XDG_RUNTIME_DIR="$base/run" DISPLAY=:97 LANG=fr_BE.UTF-8 XDG_CURRENT_DESKTOP=LXQt XDG_SESSION_TYPE=x11
  export LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORMTHEME=lxqt
  export XDG_CONFIG_DIRS=/etc/xdg/pixel-os:/etc:/etc/xdg:/usr/share XDG_DATA_DIRS=/usr/share/pixel-os:/usr/local/share:/usr/share
  unset XDG_CONFIG_HOME XDG_DATA_HOME
}
case $geste in
  pose) sh "$ici/bureau/installer.sh" --fichiers; rm -rf "$ici/bureau/ecrans/__pycache__"
    # Le python3 de certains conteneurs n'a pas GTK : prendre celui pour lequel python3-gi est fait.
    py=$(ls /usr/lib/python3/dist-packages/gi/_gi.cpython-*.so | sed 's/.*cpython-\(3\)\([0-9]*\)-.*/python\1.\2/' | head -n 1)
    "$py" -I /usr/share/pixel-os/ecrans/icones.py /usr/share/icons/Pixel-OS /usr/share/icons/Pixel-OS-barre
    sed -i "s#/usr/bin/python3 #/usr/bin/$py #" /usr/local/bin/pixel-os-ecran ;;
  ouvre)
    "$0" ferme
    session
    mkdir -p "$HOME/.config/pixel-os" "$HOME/Bureau" "$XDG_RUNTIME_DIR"; chmod 700 "$XDG_RUNTIME_DIR"
    touch "$HOME/.config/pixel-os/bienvenue"
    echo 'XDG_DESKTOP_DIR="$HOME/Bureau"' > "$HOME/.config/user-dirs.dirs"
    setsid Xvfb :97 -screen 0 "${1:-1366x768}x24" > "$base/xvfb.log" 2>&1 &
    sleep 1
    pixel-os habillage
    setsid dbus-run-session -- sh -c 'echo "$DBUS_SESSION_BUS_ADDRESS" > "$XDG_RUNTIME_DIR/adresse"; exec lxqt-session' > "$base/session.log" 2>&1 &
    sleep 8 ;;
  dans) session; DBUS_SESSION_BUS_ADDRESS=$(cat "$XDG_RUNTIME_DIR/adresse"); export DBUS_SESSION_BUS_ADDRESS; exec "$@" ;;
  photo) session; import -window root "$1" ;;
  ferme)
    for p in /proc/[0-9]*; do  # seulement les programmes de ce banc
      if tr '\0' '\n' 2>/dev/null < "$p/environ" | grep -qxF "HOME=$base/maison"; then kill -9 "${p#/proc/}" 2>/dev/null || true; fi
    done
    umount -l "$base/run/gvfs" "$base/run/doc" 2>/dev/null || true  # laissés montés par la session
    rm -rf "$base" /tmp/.X97-lock /tmp/.X11-unix/X97 ;;
  *) sed -n '2,11p' "$0"; exit 2 ;;
esac
