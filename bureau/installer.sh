#!/bin/sh
# Installe le bureau Pixel OS (LXQt habillé, en français de Belgique) sur Debian 13.
# Retour aux réglages d'origine (les logiciels restent) : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive
ici=$(cd "$(dirname "$0")" && pwd)

# Tout ce qui est à nous. Rien n'écrase un fichier des paquets Debian :
# la session lit d'abord /etc/xdg/pixel-os et /usr/share/pixel-os (voir $session).
nous=/usr/share/pixel-os
reglages=/etc/xdg/pixel-os
session=/etc/X11/Xsession.d/55pixel-os
connexion=/etc/sddm.conf.d/pixel-os.conf
icones=/usr/share/icons/Pixel-OS
sauvegarde=/var/lib/pixel-os/bureau
polices=/etc/fonts/conf.d/56-pixel-os.conf
gnome=/usr/share/glib-2.0/schemas/90_pixel-os.gschema.override
systeme="etc/locale.gen etc/default/locale etc/default/keyboard etc/timezone etc/localtime \
  etc/firefox/policies/policies.json etc/thunderbird/policies/policies.json"

rm -rf "$nous/applications" "$nous/barre" "$nous/menu" "$nous/fond.svg" \
  "$nous/ouvre-dossier" "$nous/symbole.svg" "$nous/verrou.png" "$reglages" "$session" "$connexion" \
  "$polices" "$gnome" "$icones" "$icones-barre" /usr/share/lxqt/themes/Pixel-OS /usr/share/themes/Pixel-OS \
  /usr/share/sddm/themes/pixel-os

# Fichier partagé avec le module plume/ : on n'y touche que nos lignes.
defauts=/etc/xdg/lxqt-mimeapps.list
if [ -f "$defauts" ]; then
  sed -i -E '/=(pcmanfm-qt|firefox-esr|thunderbird|lximage-qt|vlc|qpdfview)\.desktop$/d' "$defauts"
  if ! grep -qvxF '[Default Applications]' "$defauts"; then rm "$defauts"; fi
fi

if [ "${1:-}" = --retirer ]; then
  if [ -d "$sauvegarde" ]; then
    for f in $systeme; do
      rm -f "/$f"
      if [ -e "$sauvegarde/$f" ] || [ -L "$sauvegarde/$f" ]; then cp -a "$sauvegarde/$f" "/$f"; fi
    done
    rm -rf "$sauvegarde"
    locale-gen
  fi
  [ ! -d "${gnome%/*}" ] || glib-compile-schemas "${gnome%/*}"
  fc-cache
  rmdir --ignore-fail-on-non-empty "$nous" /var/lib/pixel-os 2>/dev/null || true
  echo "Habillage retiré, effectif à la prochaine connexion."
  exit 0
fi

apt-get update
# Sans les paquets « recommandés » : ils ajoutent un second bureau et des doublons.
apt-get install -y --no-install-recommends \
  xserver-xorg sddm lxqt-core openbox picom lxqt-powermanagement lxqt-sudo lxqt-archiver lxqt-about \
  lximage-qt qpdfview qpdfview-translations xdg-desktop-portal-lxqt \
  xdg-user-dirs xdg-utils gvfs-backends udisks2 papirus-icon-theme \
  qt6-svg-plugins qt6-image-formats-plugins kde-style-breeze kde-style-breeze-qt5 qt5-gtk-platformtheme i3lock \
  network-manager nm-tray pipewire-audio pavucontrol-qt cups system-config-printer \
  firefox-esr firefox-esr-l10n-fr thunderbird thunderbird-l10n-fr kcalc plasma-discover \
  fonts-sora fonts-manrope locales console-setup tzdata qt6-translations-l10n \
  lxqt-session-l10n lxqt-panel-l10n lxqt-config-l10n lxqt-powermanagement-l10n lxqt-sudo-l10n \
  lxqt-archiver-l10n lxqt-about-l10n lxqt-notificationd-l10n lxqt-policykit-l10n lxqt-runner-l10n \
  lxqt-globalkeys-l10n liblxqt-l10n libfm-qt-l10n pcmanfm-qt-l10n lximage-qt-l10n nm-tray-l10n \
  pavucontrol-qt-l10n

# Langue, clavier, fuseau et règles des navigateurs d'origine, gardés une seule fois.
# Après les paquets : certains de ces fichiers viennent d'eux, --retirer doit les rendre.
if [ ! -d "$sauvegarde" ]; then
  for f in $systeme; do
    mkdir -p "$sauvegarde/${f%/*}"
    if [ -e "/$f" ] || [ -L "/$f" ]; then cp -a "/$f" "$sauvegarde/$f"; fi
  done
fi

# Français de Belgique, clavier belge, heure de Bruxelles
sed -i 's/^# *\(fr_BE.UTF-8 UTF-8\)/\1/' /etc/locale.gen
locale-gen
update-locale LANG=fr_BE.UTF-8
printf 'XKBMODEL="pc105"\nXKBLAYOUT="be"\nXKBVARIANT=""\nXKBOPTIONS=""\nBACKSPACE="guess"\n' > /etc/default/keyboard
ln -sf /usr/share/zoneinfo/Europe/Brussels /etc/localtime
echo Europe/Brussels > /etc/timezone

mkdir -p "$reglages/openbox" "$nous/applications" "$nous/barre" "$nous/menu" "${connexion%/*}" \
  "$icones/apps" "$icones/places" "$icones-barre/etat"
cp -r "$ici"/xdg/. "$reglages"/
cp -r "$ici"/partage/. /usr/share/

# Mêmes polices partout, applis GTK 4 comprises
cp "$ici/polices.conf" "$polices"
cp "$ici/gnome.override" "$gnome"
glib-compile-schemas "${gnome%/*}"
fc-cache

# Firefox et Thunderbird : accueil sobre. Ce sont des valeurs par défaut, tout reste modifiable.
for f in firefox thunderbird; do
  mkdir -p "/etc/$f/policies"
  cp "$ici/$f.json" "/etc/$f/policies/policies.json"
done

grep -qxF '[Default Applications]' "$defauts" 2>/dev/null || echo '[Default Applications]' >> "$defauts"
sed -i "/^\[Default Applications\]\$/r $ici/associations.txt" "$defauts"

cat > "$session" <<'FIN'
# Pixel OS : nos réglages d'abord, puis ceux de Debian. ~/.config reste prioritaire.
export XDG_CONFIG_DIRS="/etc/xdg/pixel-os:${XDG_CONFIG_DIRS:-/etc:/etc/xdg:/usr/share}"
export XDG_DATA_DIRS="/usr/share/pixel-os:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"
# Documents, Images, Musique… créés avant le bureau, avec leur nom français
xdg-user-dirs-update || true
# À la première connexion : ces dossiers dans le volet de Fichiers et des fenêtres « Ouvrir »
if [ ! -e "$HOME/.config/gtk-3.0/bookmarks" ]; then
  mkdir -p "$HOME/.config/gtk-3.0"
  for d in DOCUMENTS PICTURES MUSIC VIDEOS DOWNLOAD; do
    d=$(xdg-user-dir "$d")
    [ "$d" = "$HOME" ] || echo "file://$(printf %s "$d" | sed 's/%/%25/g;s/ /%20/g;s/é/%C3%A9/g')"
  done > "$HOME/.config/gtk-3.0/bookmarks"
fi
FIN
printf '[Theme]\nCurrent=pixel-os\nCursorTheme=Adwaita\n' > "$connexion"

# Fenêtres : la configuration de Debian, avec notre thème, nos titres et un seul bureau
sed -e 's|<name>Clearlooks</name>|<name>Pixel-OS</name>|' -e 's|<titleLayout>.*<|<titleLayout>LIMC<|' \
  -e 's|<number>4</number>|<number>1</number>|' \
  -e '/<font place="[AI].*Window">/,/<\/font>/{s|<name>.*<|<name>Sora<|;s|<size>.*<|<size>13<|;s|<weight>.*<|<weight>Semibold<|}' \
  -e '/<font place="[MAI].*\(Header\|Item\|Display\)">/,/<\/font>/{s|<name>.*<|<name>Manrope<|;s|<size>.*<|<size>12<|}' \
  /etc/xdg/openbox/rc.xml > "$reglages/openbox/rc.xml"

# PC de bureau : sans batterie, LXQt afficherait un avertissement à chaque connexion.
ls /sys/class/power_supply/BAT* >/dev/null 2>&1 ||
  echo 'enableBatteryWatcher=false' >> "$reglages/lxqt/lxqt-powermanagement.conf"

# Icônes : les nôtres, et Papirus pour tout le reste
trait() { # couleur, tracé, fichier
  printf '<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24"><path fill="none" stroke="%s" stroke-width="1.7" d="%s"/></svg>\n' "$1" "$2" > "$3"
}
grep -v '^#' "$ici/icones.txt" | while IFS='|' read -r nom alias trace; do
  trait '#000' "$trace" "$icones/apps/pixel-os-$nom.svg"
  trait '#F3F6F5' "$trace" "$icones/apps/pixel-os-$nom-clair.svg"
  for a in $alias; do ln -s "pixel-os-$nom.svg" "$icones/apps/$a.svg"; done
done
grep -v '^#' "$ici/dossiers.txt" | while IFS='|' read -r alias motif; do
  for a in $alias; do
    printf '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 -4 80 80"><path d="M4 8h28l8 10h36v46H4z"/><path fill="none" stroke="#fff" stroke-width="2.5" d="%s"/></svg>\n' "$motif" > "$icones/places/$a.svg"
  done
done
cat > "$icones/index.theme" <<'FIN'
[Icon Theme]
Name=Pixel OS
Inherits=breeze,Papirus-Light,hicolor
Directories=apps,places

[apps]
Size=48
MinSize=16
MaxSize=512
Type=Scalable
Context=Applications

[places]
Size=48
MinSize=16
MaxSize=512
Type=Scalable
Context=Places
FIN
# Dans la barre, sombre : le même trait en clair, Papirus pour les cas rares
ln -s ../Papirus-Dark/24x24/panel "$icones-barre/panel"
grep -v '^#' "$ici/etat.txt" | while IFS='|' read -r alias trace; do
  for a in $alias; do trait '#F3F6F5' "$trace" "$icones-barre/etat/$a.svg"; done
done
# « Toutes les applications », dans le menu clair
trait '#000' "M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z" "$icones-barre/etat/folder.svg"
ln -s "$nous/symbole.svg" "$icones-barre/etat/lxqt-about.svg"
cat > "$icones-barre/index.theme" <<'FIN'
[Icon Theme]
Name=Pixel OS (barre)
Inherits=Pixel-OS,Papirus-Dark,hicolor
Directories=etat,panel
Hidden=true

[etat]
Size=24
MinSize=16
MaxSize=64
Type=Scalable
Context=Status

[panel]
Size=24
MinSize=16
MaxSize=64
Type=Scalable
Context=Status
FIN

# Menu : des noms simples, et les outils techniques masqués (toujours lançables).
# On travaille sur des copies prioritaires, jamais sur les fichiers des paquets.
copie() { # lanceur, ligne à ajouter
  [ -f "/usr/share/applications/$1.desktop" ] || return 0
  sed -e '/^NoDisplay=/d' -e "s/^\[Desktop Entry\]\$/&\n$2/" "/usr/share/applications/$1.desktop" > "$nous/applications/$1.desktop"
}
renomme() {
  copie "$1" "Name=@NOM@"
  [ ! -f "$nous/applications/$1.desktop" ] ||
    sed -i -e '/^\[Desktop Action/,$b' -e '/^Name\[/d' -e '/^Name=@NOM@/!{/^Name=/d}' \
      -e '/^GenericName/d' -e "s|@NOM@|$2|" "$nous/applications/$1.desktop"
}
renomme pcmanfm-qt "Fichiers"
renomme firefox-esr "Internet (Firefox)"
renomme thunderbird "Courriel (Thunderbird)"
renomme lximage-qt "Photos"
renomme qpdfview "Lecteur PDF"
renomme vlc "Musique et vidéos (VLC)"
# VLC est en Qt 5 : il prend police et dialogues dans nos réglages GTK, comme le reste du bureau.
vlc="env QT_QPA_PLATFORMTHEME=gtk3 vlc --no-qt-system-tray"
[ ! -f "$nous/applications/vlc.desktop" ] || sed -i "s|^Exec=/usr/bin/vlc|Exec=$vlc|" "$nous/applications/vlc.desktop"
renomme org.kde.discover "Logithèque"
renomme org.kde.kcalc "Calculatrice"
renomme system-config-printer "Imprimantes"
renomme pavucontrol-qt "Son"
renomme lxqt-config "Réglages"
for f in picom nm-tray qterminal qterminal-drop lxqt-about lxqt-archiver lxqt-lockscreen lxqt-hibernate \
  lxqt-config-session lxqt-config-file-associations lxqt-config-globalkeyshortcuts lxqt-config-locale \
  openbox compton display-im7.q16 vim
do copie "$f" "NoDisplay=true"; done

# Lanceurs de la barre (icône claire) et des favoris du menu (icône foncée).
# Un programme absent n'apparaît simplement pas (TryExec).
lanceur() { # icône, nom, commande, programme requis, dossiers
  for d in $5; do
    if [ "$d" = barre ]; then i=-clair; else i=; fi
    printf '[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nTryExec=%s\nIcon=pixel-os-%s%s\n' \
      "$2" "$3" "$4" "$1" "$i" > "$nous/$d/$1.desktop"
  done
}
lanceur fichiers "Fichiers" pcmanfm-qt pcmanfm-qt "barre menu"
lanceur internet "Internet" firefox-esr firefox-esr "barre menu"
lanceur courriel "Courriel" thunderbird thunderbird "barre menu"
lanceur plume "Plume" plume plume "barre menu"
lanceur photos "Photos" "sh $nous/ouvre-dossier PICTURES lximage-qt" lximage-qt "barre menu"
lanceur musique "Musique" "sh $nous/ouvre-dossier MUSIC $vlc" vlc "barre menu"
lanceur videos "Vidéos" "sh $nous/ouvre-dossier VIDEOS $vlc" vlc "barre menu"
lanceur logitheque "Logithèque" plasma-discover plasma-discover "barre menu"
lanceur reglages "Réglages" lxqt-config lxqt-config barre
lanceur calculatrice "Calculatrice" kcalc kcalc menu
lanceur imprimante "Imprimantes" system-config-printer system-config-printer menu
lanceur aide "Aide et à propos" "xdg-open $nous/a-propos.html" xdg-open menu

echo "Bureau installé. Redémarrez pour le voir."
