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
kvantum=/usr/share/Kvantum/Pixel-OS
sauvegarde=/var/lib/pixel-os/bureau
polices=/etc/fonts/conf.d/56-pixel-os.conf
gnome=/usr/share/glib-2.0/schemas/90_pixel-os.gschema.override
systeme="etc/locale.gen etc/default/locale etc/default/keyboard etc/timezone etc/localtime \
  etc/thunderbird/policies/policies.json"

rm -rf "$nous/applications" "$nous/barre" "$nous/menu" "$nous/desktop-directories" "$nous/fond.svg" "$nous/fond.jpg" \
  "$nous/ouvre-dossier" "$nous/symbole.svg" "$nous/verrou.png" /opt/brave.com/brave/initial_preferences \
  /usr/lib/libreoffice/share/registry/pixel-os.xcd /usr/local/bin/lxqt-about "$reglages" "$session" "$connexion" \
  "$polices" "$gnome" "$icones" "$icones-barre" /usr/share/lxqt/themes/Pixel-OS /usr/share/themes/Pixel-OS \
  /usr/share/sddm/themes/pixel-os "$kvantum"

# Fichier partagé avec le module plume/ : on n'y touche que nos lignes.
defauts=/etc/xdg/lxqt-mimeapps.list
if [ -f "$defauts" ]; then
  sed -i -E '/=(pcmanfm-qt|firefox-esr|brave-browser|thunderbird|lximage-qt|vlc|qpdfview)\.desktop$/d' "$defauts"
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
  systemctl disable pixel-os-flatpak.timer 2>/dev/null || true
  rm -f /etc/systemd/system/pixel-os-flatpak.service /etc/systemd/system/pixel-os-flatpak.timer
  rmdir --ignore-fail-on-non-empty "$nous" /var/lib/pixel-os 2>/dev/null || true
  echo "Habillage retiré, effectif à la prochaine connexion."
  exit 0
fi

# Brave n'est pas dans Debian : sa source officielle, qui le tient aussi à jour.
apt-get install -y ca-certificates curl
cle=/usr/share/keyrings/brave-browser-archive-keyring.gpg
depot=https://brave-browser-apt-release.s3.brave.com
curl -fsSL --retry 3 -o "$cle" "$depot/brave-browser-archive-keyring.gpg"
printf 'Types: deb\nURIs: %s\nSuites: stable\nComponents: main\nArchitectures: amd64\nSigned-By: %s\n' \
  "$depot" "$cle" > /etc/apt/sources.list.d/brave-browser.sources
apt-get update
# Sans les paquets « recommandés » : ils ajoutent un second bureau et des doublons.
apt-get install -y --no-install-recommends \
  xserver-xorg sddm lxqt-core xfwm4 picom lxqt-powermanagement lxqt-sudo lxqt-archiver lxqt-about \
  lximage-qt qpdfview qpdfview-translations xdg-desktop-portal-lxqt \
  xdg-user-dirs xdg-utils gvfs-backends udisks2 papirus-icon-theme \
  qt6-svg-plugins qt6-image-formats-plugins qt-style-kvantum qt-style-kvantum-themes qt5-gtk-platformtheme i3lock \
  libreoffice-calc libreoffice-impress libreoffice-qt6 libreoffice-l10n-fr \
  lxqt-admin simple-scan sane-airscan ipp-usb printer-driver-all hplip cheese blueman screengrab ntfs-3g exfatprogs \
  network-manager nm-tray pipewire-audio pavucontrol-qt cups system-config-printer \
  brave-browser flatpak plasma-discover-backend-flatpak thunderbird thunderbird-l10n-fr kcalc plasma-discover \
  fonts-sora fonts-inter locales console-setup tzdata qt6-translations-l10n \
  lxqt-session-l10n lxqt-panel-l10n lxqt-config-l10n lxqt-powermanagement-l10n lxqt-sudo-l10n \
  lxqt-archiver-l10n lxqt-about-l10n lxqt-notificationd-l10n lxqt-policykit-l10n lxqt-runner-l10n \
  lxqt-globalkeys-l10n liblxqt-l10n libfm-qt-l10n pcmanfm-qt-l10n lximage-qt-l10n nm-tray-l10n \
  pavucontrol-qt-l10n qterminal-l10n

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

mkdir -p "$reglages" "$nous/applications" "$nous/barre" "$nous/menu" "${connexion%/*}" \
  "$icones/apps" "$icones/places" "$icones-barre"
cp -r "$ici"/xdg/. "$reglages"/
cp -r "$ici"/partage/. /usr/share/

# Mêmes polices partout, applis GTK 4 comprises
cp "$ici/polices.conf" "$polices"
cp "$ici/gnome.override" "$gnome"
glib-compile-schemas "${gnome%/*}"
fc-cache

# Brave et Thunderbird : accueil sobre. Ce sont des valeurs par défaut, tout reste modifiable.
cp "$ici/brave.json" /opt/brave.com/brave/initial_preferences
cp "$ici/libreoffice.xcd" /usr/lib/libreoffice/share/registry/pixel-os.xcd
mkdir -p /etc/thunderbird/policies
cp "$ici/thunderbird.json" /etc/thunderbird/policies/policies.json

# Les applications Flatpak de Flathub, dans la Logithèque
# Mises à jour quotidiennes, sans question ni redémarrage, comme pour le reste du système.
printf '[Unit]\nDescription=Mise à jour des applications Flatpak\nWants=network-online.target\nAfter=network-online.target\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/flatpak update --system -y --noninteractive\n' \
  > /etc/systemd/system/pixel-os-flatpak.service
printf '[Unit]\nDescription=Mise à jour quotidienne des applications Flatpak\n\n[Timer]\nOnCalendar=daily\nRandomizedDelaySec=1h\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n' \
  > /etc/systemd/system/pixel-os-flatpak.timer
systemctl enable pixel-os-flatpak.timer
flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo

grep -qxF '[Default Applications]' "$defauts" 2>/dev/null || echo '[Default Applications]' >> "$defauts"
sed -i "/^\[Default Applications\]\$/r $ici/associations.txt" "$defauts"

cat > "$session" <<'FIN'
# Pixel OS : nos réglages d'abord, puis ceux de Debian. ~/.config reste prioritaire.
export XDG_CONFIG_DIRS="/etc/xdg/pixel-os:${XDG_CONFIG_DIRS:-/etc:/etc/xdg:/usr/share}"
export XDG_DATA_DIRS="/usr/share/pixel-os:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"
# LibreOffice ne reconnaît pas LXQt : sans cela, son apparence date de 1995
export SAL_USE_VCLPLUGIN=qt6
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

# Boutons, menus et ascenseurs arrondis : le thème KvYaru de Kvantum, à nos couleurs.
# Nos teintes sont appliquées ici, pour suivre la version de Debian sans en garder une copie.
teintes='s/#e95420/#128371/gI;s/#e4490c/#0D6B5C/gI;s/#eb6637/#1B9581/gI;s/#f07746/#2BA791/gI;s/#f57745/#2BA791/gI;s/#ca613f/#128371/gI
s/#f7f7f7/#F3F5F8/gI;s/#f5f5f5/#EFF2F5/gI;s/#f0f0f0/#EAEEF2/gI;s/#e9e9e9/#E3E8ED/gI;s/#e7e7e7/#E1E7EC/gI;s/#dedede/#D8DFE6/gI;s/#dbdbdb/#D5DCE3/gI
s/#d6d6d6/#D0D8E0/gI;s/#d2d2d2/#CCD4DC/gI;s/#d1d1d1/#CBD3DB/gI;s/#cecece/#C8D0D9/gI;s/#c8c8c8/#C1CAD3/gI;s/#c4c4c4/#BDC7D0/gI;s/#bababa/#B2BCC6/gI
s/#3d3d3d/#2A323C/gI;s/#646464/#5F6B78/gI;s/#1397c3/#0A7C6A/gI'
mkdir -p "$kvantum"
for e in svg kvconfig; do sed "$teintes" /usr/share/Kvantum/KvYaru/KvYaru.$e > "$kvantum/Pixel-OS.$e"; done
sed -i 's/^scroll_width=.*/scroll_width=10/;s/^layout_spacing=.*/layout_spacing=7/;s/^layout_margin=.*/layout_margin=9/' "$kvantum/Pixel-OS.kvconfig"

# PC de bureau : sans batterie, LXQt afficherait un avertissement à chaque connexion.
ls /sys/class/power_supply/BAT* >/dev/null 2>&1 ||
  echo 'enableBatteryWatcher=false' >> "$reglages/lxqt/lxqt-powermanagement.conf"

# Icônes : Papirus, moderne et en couleurs, avec des dossiers turquoise
papirus=/usr/share/icons/Papirus/64x64/places
for f in "$papirus"/folder-teal*.svg; do
  n=${f##*/folder-teal}
  ln -s "$f" "$icones/places/folder$n"
done
for paire in inode-directory: user-home:-home folder-home:-home user-desktop:-desktop folder-images:-pictures folder-video:-videos; do
  if [ -e "$papirus/folder-teal${paire#*:}.svg" ]; then ln -sf "$papirus/folder-teal${paire#*:}.svg" "$icones/places/${paire%%:*}.svg"; fi
done
[ -e "$icones/places/user-home.svg" ] || ln -s "$papirus/folder-teal.svg" "$icones/places/user-home.svg"
ln -s /usr/share/icons/Papirus/64x64/devices/scanner.svg "$icones/apps/simple-scan.svg"
theme_icones() { # dossier, nom, hérite de
  printf '[Icon Theme]\nName=%s\nInherits=%s,hicolor\nDirectories=apps,places\n\n' "$2" "$3" > "$1/index.theme"
  for d in apps:Applications places:Places; do
    printf '[%s]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=%s\n\n' "${d%:*}" "${d#*:}" >> "$1/index.theme"
  done
}
theme_icones "$icones" "Pixel OS" Papirus
# Notre logo partout où LXQt montrerait le sien
for n in lxqt-about start-here start-here-lxqt lxqt desktop-environment-lxqt; do ln -s "$nous/symbole.svg" "$icones/apps/$n.svg"; done
for n in lxqt-config preferences-desktop; do ln -s /usr/share/icons/Papirus/64x64/apps/preferences-system.svg "$icones/apps/$n.svg"; done
# La barre est sombre : mêmes applications, symboles clairs
cp -r "$icones/apps" "$icones/places" "$icones-barre/"
theme_icones "$icones-barre" "Pixel OS (barre)" Papirus-Dark
# Son, réseau, batterie : LXQt les reteinte en sombre s'ils gardent leur classe de couleur, donc invisibles ici
cd /usr/share/icons/Papirus/22x22/panel
for f in audio-volume*.svg network*.svg nm-*.svg battery*.svg bluetooth*.svg blueman*.svg; do
  sed -E '/class="ColorScheme-Text"/{s/fill:currentColor/fill:#E9EDF1/;s/class="ColorScheme-Text"//}' "$f" > "$icones-barre/apps/$f"
done
cd "$ici"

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
renomme brave-browser "Internet (Brave)"
renomme thunderbird "Courriel (Thunderbird)"
renomme lximage-qt "Photos"
renomme qterminal "Terminal"
renomme libreoffice-calc "Tableur (Calc)"
renomme libreoffice-impress "Présentations (Impress)"
renomme simple-scan "Numériser"
renomme org.gnome.Cheese "Appareil photo"
renomme screengrab "Capture d'écran"
renomme blueman-manager "Bluetooth"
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
for f in libreoffice-startcenter libreoffice-draw libreoffice-math libreoffice-xsltfilter hplip blueman-adapters picom nm-tray qterminal-drop lxqt-about lxqt-archiver lxqt-lockscreen lxqt-hibernate \
  lxqt-config-session lxqt-config-file-associations lxqt-config-globalkeyshortcuts lxqt-config-locale \
  xfce-wm-settings xfce-wmtweaks-settings xfce-workspaces-settings kvantummanager compton display-im7.q16 vim
do copie "$f" "NoDisplay=true"; done

# Le logo en bas du menu ouvre notre page « À propos », pas celle de LXQt.
printf '#!/bin/sh\nexec xdg-open %s/a-propos.html\n' "$nous" > /usr/local/bin/lxqt-about
chmod +x /usr/local/bin/lxqt-about

# Lanceurs de la barre et des favoris du menu.
# Un programme absent n'apparaît simplement pas (TryExec).
lanceur() { # fichier, nom, commande, programme requis, icône, dossiers
  for d in $6; do
    printf '[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nTryExec=%s\nIcon=%s\n' \
      "$2" "$3" "$4" "$5" > "$nous/$d/$1.desktop"
  done
}
lanceur fichiers "Fichiers" pcmanfm-qt pcmanfm-qt system-file-manager "barre menu"
lanceur internet "Internet" brave-browser brave-browser brave-browser "barre menu"
lanceur courriel "Courriel" thunderbird thunderbird thunderbird "barre menu"
lanceur plume "Plume, documents" plume plume plume "barre menu"
lanceur tableur "Tableur" "libreoffice --calc" libreoffice libreoffice-calc menu
lanceur presentation "Présentations" "libreoffice --impress" libreoffice libreoffice-impress menu
lanceur photos "Photos" "sh $nous/ouvre-dossier PICTURES lximage-qt" lximage-qt shotwell "barre menu"
lanceur musique "Musique" "sh $nous/ouvre-dossier MUSIC $vlc" vlc elisa "barre menu"
lanceur videos "Vidéos" "sh $nous/ouvre-dossier VIDEOS $vlc" vlc vlc "barre menu"
lanceur camera "Appareil photo" cheese cheese cheese menu
lanceur scanner "Numériser" simple-scan simple-scan scanner menu
lanceur imprimante "Imprimantes" system-config-printer system-config-printer printer menu
lanceur calculatrice "Calculatrice" kcalc kcalc accessories-calculator menu
lanceur logitheque "Logithèque" plasma-discover plasma-discover plasmadiscover "barre menu"
lanceur reglages "Réglages" lxqt-config lxqt-config preferences-system barre
lanceur aide "Aide et contact" "xdg-open $nous/a-propos.html" xdg-open help-browser menu

echo "Bureau installé. Redémarrez pour le voir."
