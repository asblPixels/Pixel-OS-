#!/bin/sh
# Installe le bureau Pixel OS (LXQt habillé, en français de Belgique) sur Debian 13.
# Retour aux réglages d'origine (les logiciels restent) : sudo ./installer.sh --retirer
# --fichiers : l'habillage seul, pour les mises à jour (maj/). Ni paquet, ni Internet, ni langue, clavier ou fuseau.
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

# Un dock ouvert efface ses icônes dès que leurs lanceurs disparaissent : il reviendra au redémarrage.
pkill -x plank || true
rm -rf "$nous/applications" "$nous/barre" "$nous/menu" "$nous/desktop-directories" "$nous/fond.svg" "$nous/fond.jpg" \
  "$nous/ouvre-dossier" "$nous/symbole.svg" "$nous/symbole-clair.svg" "$nous/pix.svg" "$nous/applis.svg" "$nous/verrou.png" \
  "$nous/fonds" "$nous/rofi" "$nous/dock" "$nous/grille" "$nous/file-manager" "$nous/avances" "$nous/apparences" "$nous/sombre.sed" "$nous/ecrans" "$nous/couleurs" "$nous/clavier" "$nous/sons" "$nous/habillage" /usr/local/bin/pixel-os \
  /usr/local/bin/pixel-os-ecran /usr/local/bin/pixel-os-sudo /usr/local/bin/lxqt-sudo \
  /usr/local/bin/pixel-os-terminal /usr/share/qtermwidget6/color-schemes/Pixel-OS.colorscheme \
  /usr/share/plank/themes/Pixel-OS* /opt/brave.com/brave/initial_preferences \
  /usr/lib/libreoffice/share/registry/pixel-os.xcd /usr/local/bin/lxqt-about /usr/local/bin/lxqt-config /usr/share/polkit-1/rules.d/40-pixel-os.rules "$reglages" "$session" "$connexion" \
  "$polices" "$gnome" "$icones" "$icones-barre" "$icones"-dossiers-* "$icones-barre"-dossiers-* "$icones"-Windows* "$icones"-Mac* /usr/share/themes/Pixel-OS* /usr/share/fonts/truetype/pixel-os \
  /usr/share/sddm/themes/pixel-os "$kvantum"

# Fichier partagé avec le module plume/ : on n'y touche que nos lignes.
defauts=/etc/xdg/lxqt-mimeapps.list
if [ -f "$defauts" ]; then
  sed -i -E '/=(pcmanfm-qt|firefox-esr|brave-browser|thunderbird|lximage-qt|vlc|qpdfview|org\.kde\.discover)\.desktop$/d' "$defauts"
  if ! grep -qvxF '[Default Applications]' "$defauts"; then rm "$defauts"; fi
fi

if [ "${1:-}" = --retirer ]; then
  # Seulement ici : si ces thèmes manquent un instant, un bureau ouvert passe à celui de LXQt et l'enregistre.
  rm -rf /usr/share/lxqt/themes/Pixel-OS*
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
  systemctl enable blueman-mechanism.service 2>/dev/null || true
  rm -f /etc/systemd/system/pixel-os-flatpak.service /etc/systemd/system/pixel-os-flatpak.timer
  rmdir --ignore-fail-on-non-empty "$nous" /var/lib/pixel-os 2>/dev/null || true
  echo "Habillage retiré, effectif à la prochaine connexion."
  exit 0
fi

if [ "${1:-}" != --fichiers ]; then
# Brave n'est pas dans Debian : sa source officielle, qui le tient aussi à jour.
apt-get install -y ca-certificates curl
cle=/usr/share/keyrings/brave-browser-archive-keyring.gpg
depot=https://brave-browser-apt-release.s3.brave.com
curl -fsSL --retry 3 -o "$cle" "$depot/brave-browser-archive-keyring.gpg"
printf 'Types: deb\nURIs: %s\nSuites: stable\nComponents: main\nArchitectures: amd64\nSigned-By: %s\n' \
  "$depot" "$cle" > /etc/apt/sources.list.d/brave-browser.sources
apt-get update
# Sans les paquets « recommandés » : ils ajoutent un second bureau et des doublons.
# Il faut donc nommer soi-même ceux qui comptent : sans wpasupplicant, pas de Wi-Fi ; printer-driver-all seul est vide.
apt-get install -y --no-install-recommends \
  xserver-xorg xserver-xorg-input-libinput sddm lxqt-core xfwm4 picom rofi plank xfconf lxqt-powermanagement lxqt-sudo lxqt-archiver lxqt-about \
  lximage-qt qpdfview qpdfview-translations xdg-desktop-portal xdg-desktop-portal-lxqt xdg-desktop-portal-gtk \
  xdg-user-dirs xdg-utils x11-utils gvfs-backends udisks2 papirus-icon-theme \
  qt6-svg-plugins qt6-image-formats-plugins qt-style-kvantum qt-style-kvantum-themes qt5-gtk-platformtheme i3lock \
  libreoffice-calc libreoffice-impress libreoffice-qt6 libreoffice-l10n-fr \
  lxqt-admin simple-scan sane-airscan ipp-usb printer-driver-all hplip cheese blueman screengrab ntfs-3g exfatprogs \
  wpasupplicant wireless-regdb systemd-timesyncd rtkit \
  printer-driver-brlaser printer-driver-c2esp printer-driver-cjet printer-driver-dymo printer-driver-escpr printer-driver-foo2zjs \
  printer-driver-fujixerox printer-driver-gutenprint printer-driver-m2300w printer-driver-min12xxw printer-driver-oki \
  printer-driver-pnm2ppa printer-driver-postscript-hp printer-driver-ptouch printer-driver-pxljr printer-driver-sag-gdi printer-driver-splix \
  cups-pk-helper system-config-printer-udev libnss-mdns zip unzip eject hunspell-fr gvfs-fuse usbmuxd liblxqt-backlight-helper \
  network-manager nm-tray pipewire-audio pavucontrol-qt cups system-config-printer \
  modemmanager apparmor pkexec python3-gi gir1.2-gtk-3.0 gir1.2-polkit-1.0 cups-browsed python3-smbc sane-utils printer-driver-c2050 foomatic-db-compressed-ppds openprinting-ppds \
  ffmpegthumbnailer qpdfview-ps-plugin qpdfview-djvu-plugin qps man-db \
  network-manager-l10n lxqt-admin-l10n qt-style-kvantum-l10n \
  brave-browser flatpak plasma-discover-backend-flatpak thunderbird thunderbird-l10n-fr kcalc plasma-discover \
  locales console-setup tzdata qt6-translations-l10n \
  lxqt-session-l10n lxqt-panel-l10n lxqt-config-l10n lxqt-powermanagement-l10n lxqt-sudo-l10n \
  lxqt-archiver-l10n lxqt-about-l10n lxqt-notificationd-l10n lxqt-policykit-l10n lxqt-runner-l10n \
  lxqt-globalkeys-l10n liblxqt-l10n libfm-qt-l10n pcmanfm-qt-l10n lximage-qt-l10n nm-tray-l10n \
  pavucontrol-qt-l10n qterminal-l10n fonts-jetbrains-mono zutty-

# Le Bluetooth réveille ce service quand il en a besoin (D-Bus) : inutile de l'attendre à l'allumage.
systemctl disable blueman-mechanism.service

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
fi

mkdir -p "$reglages" "$nous/applications" "$nous/barre" "$nous/menu" "${connexion%/*}" \
  "$icones/apps" "$icones/places" "$icones-barre"
cp -r "$ici"/xdg/. "$reglages"/
cp -r "$ici"/partage/. /usr/share/

# Sept apparences : Pixel OS (par défaut), Pixstyle (Givre, Obsidienne, Prisme), façon Windows 10, façon Windows 11 et façon Mac
cp "$ici/pixel-os" /usr/local/bin/pixel-os
chmod 755 /usr/local/bin/pixel-os
install -m 755 "$ici/pixel-os-terminal" /usr/local/bin/pixel-os-terminal
# Les écrans de Pixel OS, à la forme du thème en cours : la demande de mot de passe, pour polkit et pour sudo
cp -r "$ici/ecrans" "$nous/ecrans"
cp -r "$ici/clavier" "$nous/clavier"
# Le service déjà prêt répond sans attendre le démarrage de Python, sensible sur un vieux PC.
cat > /usr/local/bin/pixel-os-ecran <<FIN
#!/bin/sh
case "\${1:-}" in demarrer | recherche | centre | accueil | applis | maj | reglages | capture | actualise)
  e=be.asblpixels.PixelOS.Ecran
  ! dbus-send --session --print-reply --dest=\$e /be/asblpixels/PixelOS/Ecran \$e.Bascule "string:\$1" >/dev/null 2>&1 || exit 0 ;;
esac
exec /usr/bin/python3 -I $nous/ecrans/ecran.py "\$@"
FIN
# Une couleur au choix : les règles qui passent de notre turquoise à chacune, et leurs pastilles
mkdir -p "$nous/couleurs"
python3 -I "$nous/ecrans/couleurs.py" "$nous/couleurs"
# Les petits sons de Pixstyle
mkdir -p "$nous/sons"
python3 -I "$nous/ecrans/sons.py" "$nous/sons"
printf '#!/bin/sh\nexec /usr/local/bin/pixel-os-ecran sudo\n' > /usr/local/bin/pixel-os-sudo
cp "$ici/lxqt-sudo" /usr/local/bin/lxqt-sudo
chmod 755 /usr/local/bin/pixel-os-ecran /usr/local/bin/pixel-os-sudo /usr/local/bin/lxqt-sudo
# Les gestes courants sans mot de passe
install -D -m 644 "$ici/40-pixel-os.rules" /usr/share/polkit-1/rules.d/40-pixel-os.rules
cp -r "$ici/apparences" "$nous/apparences"
cp "$reglages/lxqt/panel.conf" "$nous/apparences/gnome/panel.conf"
# Pixstyle part des barres existantes : celle de Pixel OS, plus fine, et celle façon Windows 11.
a=$nous/apparences
sed 's/^panelSize=.*/panelSize=34/;s/^text=Applications/text=Pixel OS/;s/^plugins=.*/plugins=activites,gauche,mount,statusnotifier,tray,volume,centre,worldclock/;s/<\(\/*\)b>/<\1span>/g' "$a/gnome/panel.conf" > "$a/givre/panel.conf"
sed 's/^panelSize=.*/panelSize=46\nwidth=480\nwidth-percent=false\nalignment=0/;s/^text=Applications/text=/;s/^plugins=.*/plugins=activites,gauche,worldclock,droite,mount,statusnotifier,tray,volume,centre/;s/<\(\/*\)b>/<\1span>/g' \
  "$a/gnome/panel.conf" > "$a/obsidienne/panel.conf"
sed 's/^click=pixel-os-ecran demarrer/click=pixel-os-ecran applis/' "$a/windows11/panel.conf" > "$a/prisme/panel.conf"
# Effets des fenêtres (apparence, thème, coins, rayon et force de l'ombre, flou, flou derrière la barre), puis barre et menus de chaque apparence
themes=/usr/share/lxqt/themes
while read -r a t coin ombre force flou barre; do
  for e in riches legers; do
    # Sans carte graphique, une ombre deux fois plus étroite : elle se recalcule à chaque changement de taille.
    [ $e = riches ] || ombre=$((ombre / 2))
    sed -e "s/^$e: //;/^\(riches\|legers\): /d" -e "s/@OMBRE@/$ombre/;s/@HAUT@/$((ombre * 2 / 3))/;s/@FORCE@/$force/;s/@COIN@/$coin/;s/@FLOU@/$flou/;s/@BARRE@/$barre/" \
      "$reglages/picom.conf" > "$nous/apparences/$a/picom-$e.conf"
  done
  t=$themes/$t
  [ "$t" = "$themes/Pixel-OS" ] || cp -rT "$ici/partage/lxqt/themes/Pixel-OS" "$t"
  cat "$ici/apparences/$a/barre.qss" >> "$t/lxqt-panel.qss"
  case $a in givre | obsidienne | prisme)
    sed -i 's/"Exo 2"/"Geist"/' "$t"/*.qss
    # Leurs fenêtres : celles de Pixel OS, sous leur nom
    for n in "" -Sombre; do mkdir -p "/usr/share/themes/${t##*/}$n"; cp -rT "$ici/partage/themes/Pixel-OS$n/xfwm4" "/usr/share/themes/${t##*/}$n/xfwm4"; done ;;
  esac
done <<FIN
gnome Pixel-OS 14 30 0.45 6 true
givre Pixel-OS-Givre 18 44 0.28 9 true
obsidienne Pixel-OS-Obsidienne 16 44 0.55 9 false
prisme Pixel-OS-Prisme 18 40 0.38 9 false
windows Pixel-OS-Windows 0 16 0.40 7 true
windows11 Pixel-OS-Windows11 10 26 0.40 8 false
mac Pixel-OS-Mac 18 40 0.50 7 true
FIN
rm "$reglages/picom.conf"  # le modèle ne sert qu'ici
# Le dock façon Mac est plus rond. « Verre » : plus transparent, pour les effets riches.
for t in "" -clair; do
  for m in "" -Mac; do
    coin=18 verre=165
    [ -z "$m" ] || coin=26 verre=135
    d=/usr/share/plank/themes/Pixel-OS$m$t
    mkdir -p "$d" "$d-Verre"
    sed "s/Roundness=.*/Roundness=$coin/" "$ici/partage/plank/themes/Pixel-OS$t/dock.theme" > "$d/dock.theme"
    sed "s/^\(Fill.*;;\)[0-9]*\$/\1$verre/" "$d/dock.theme" > "$d-Verre/dock.theme"
  done
done

# Leur version sombre : les mêmes fichiers, aux couleurs de sombre.sed
cp "$ici/sombre.sed" "$nous/sombre.sed"
sombre() { sed -f "$nous/sombre.sed" "$1" > "$2"; }
for t in Pixel-OS Pixel-OS-Givre Pixel-OS-Obsidienne Pixel-OS-Prisme Pixel-OS-Windows Pixel-OS-Windows11 Pixel-OS-Mac; do
  cp -rT "$themes/$t" "$themes/$t-Sombre"
  for f in lxqt-panel.qss lxqt-notificationd.qss; do sombre "$themes/$t/$f" "$themes/$t-Sombre/$f"; done
  # Avec les effets riches, la barre prend la transparence écrite à côté de sa couleur (barre.qss).
  for v in "$t" "$t-Sombre"; do
    cp -rT "$themes/$v" "$themes/$v-Verre"
    sed -i 's|0\.[0-9]*\(); .*/\* verre \)\(0\.[0-9]*\)|\2\1\2|' "$themes/$v-Verre/lxqt-panel.qss"
  done
done
mkdir -p /usr/share/themes/Pixel-OS-Sombre/gtk-3.0
sombre /usr/share/themes/Pixel-OS/gtk-3.0/gtk.css /usr/share/themes/Pixel-OS-Sombre/gtk-3.0/gtk.css
sombre "$nous/rofi/systeme.rasi" "$nous/rofi/systeme-sombre.rasi"

# Mêmes polices partout, applis GTK 4 comprises
cp "$ici/polices.conf" "$polices"
cp "$ici/gnome.override" "$gnome"
glib-compile-schemas "${gnome%/*}"
fc-cache

# Brave et Thunderbird : accueil sobre. Ce sont des valeurs par défaut, tout reste modifiable.
# Un logiciel que l'utilisateur a retiré ne bloque pas une mise à jour.
[ ! -d /opt/brave.com/brave ] || cp "$ici/brave.json" /opt/brave.com/brave/initial_preferences
[ ! -d /usr/lib/libreoffice/share/registry ] || cp "$ici/libreoffice.xcd" /usr/lib/libreoffice/share/registry/pixel-os.xcd
mkdir -p /etc/thunderbird/policies
cp "$ici/thunderbird.json" /etc/thunderbird/policies/policies.json

# Les applications Flatpak de Flathub, dans la Logithèque
# Mises à jour quotidiennes, sans question ni redémarrage, comme pour le reste du système.
printf '[Unit]\nDescription=Mise à jour des applications Flatpak\nWants=network-online.target\nAfter=network-online.target\n\n[Service]\nType=oneshot\nExecStart=/usr/bin/flatpak update --system -y --noninteractive\n' \
  > /etc/systemd/system/pixel-os-flatpak.service
printf '[Unit]\nDescription=Mise à jour quotidienne des applications Flatpak\n\n[Timer]\nOnCalendar=daily\nRandomizedDelaySec=1h\nPersistent=true\n\n[Install]\nWantedBy=timers.target\n' \
  > /etc/systemd/system/pixel-os-flatpak.timer
if [ "${1:-}" != --fichiers ]; then
  systemctl enable pixel-os-flatpak.timer
  flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
fi

grep -qxF '[Default Applications]' "$defauts" 2>/dev/null || echo '[Default Applications]' >> "$defauts"
sed -i "/^\[Default Applications\]\$/r $ici/associations.txt" "$defauts"

cat > "$session" <<'FIN'
# Pixel OS : nos réglages d'abord, puis ceux de Debian. ~/.config reste prioritaire.
export XDG_CONFIG_DIRS="/etc/xdg/pixel-os:${XDG_CONFIG_DIRS:-/etc:/etc/xdg:/usr/share}"
export XDG_DATA_DIRS="/usr/share/pixel-os:${XDG_DATA_DIRS:-/usr/local/share:/usr/share}"
# Un script sans terminal, ou « sudo -A », ouvre notre fenêtre de mot de passe
export SUDO_ASKPASS=/usr/local/bin/pixel-os-sudo
# LibreOffice ne reconnaît pas LXQt : sans cela, son apparence date de 1995
export SAL_USE_VCLPLUGIN=qt6
# Documents, Images, Musique… créés avant le bureau, avec leur nom français
xdg-user-dirs-update || true
# Après une mise à jour : la barre choisie prend sa nouvelle forme, avant que le bureau ne la lise
/usr/local/bin/pixel-os habillage || true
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
# Version sombre : les gris clairs deviennent bleu nuit, les gris foncés du texte deviennent clairs.
nuit='s/#e95420/#128371/gI;s/#e4490c/#0D6B5C/gI;s/#eb6637/#1B9581/gI;s/#f07746/#2BA791/gI;s/#f57745/#2BA791/gI;s/#ca613f/#128371/gI
s/#fcfcfc/#2B3643/gI;s/#fff\b/#1C242E/gI;s/#fafafa/#27313D/gI;s/#f7f7f7/#232D38/gI;s/#f5f5f5/#313D4A/gI;s/#f0f0f0/#28333F/gI;s/#e9e9e9/#33404E/gI
s/#e7e7e7/#354250/gI;s/#dedede/#3A4756/gI;s/#dbdbdb/#3C4958/gI;s/#d6d6d6/#3F4D5C/gI;s/#d4d4d4/#425060/gI;s/#d2d2d2/#425060/gI;s/#d1d1d1/#43515F/gI
s/#cecece/#465564/gI;s/#c8c8c8/#4A5868/gI;s/#c4c4c4/#4E5D6D/gI;s/#bababa/#566473/gI;s/#b4b4b4/#6B7988/gI
s/#0a0a0a/#E9EDF1/gI;s/#141414/#FFFFFF/gI;s/#232323/#FFFFFF/gI;s/#2b2929/#E9EDF1/gI;s/#323232/#E9EDF1/gI;s/#3d3a3a/#E9EDF1/gI;s/#3d3d3d/#E9EDF1/gI;s/#5a5a5a/#B4BFCA/gI
s/#646464/#A3AFBC/gI;s/#787878/#94A0AD/gI;s/#828282/#8C98A5/gI;s/#1397c3/#2FD3B8/gI
/^\(highlight\|tooltip\|progress\.[a-z.]*\)\.text\.color=/!s/=white$/=#1C242E/;s/=black$/=#E9EDF1/;s/^disabled\.text\.color=.*/disabled.text.color=#8794A1/;s/^highlight\.text\.color=.*/highlight.text.color=white/
s/^\(text\.\(press\|toggle\)[a-z.]*color=\)#2B3643/\1white/;s/^\(text\.focus\.color=\)#2B3643/\1white/;s/^text\.shadow=.*/text.shadow=0/'
for e in svg kvconfig; do
  sed "$teintes" /usr/share/Kvantum/KvYaru/KvYaru.$e > "$kvantum/Pixel-OS.$e"
  sed "$nuit" /usr/share/Kvantum/KvYaru/KvYaru.$e > "$kvantum/Pixel-OSDark.$e"  # nom attendu par le style « kvantum-dark »
done
sed -i 's/^scroll_width=.*/scroll_width=10/;s/^layout_spacing=.*/layout_spacing=7/;s/^layout_margin=.*/layout_margin=9/' "$kvantum"/*.kvconfig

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
theme_icones() { # dossier, nom, hérite de
  printf '[Icon Theme]\nName=%s\nInherits=%s,hicolor\nDirectories=apps,places\n\n' "$2" "$3" > "$1/index.theme"
  for d in apps:Applications places:Places; do
    printf '[%s]\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\nContext=%s\n\n' "${d%:*}" "${d#*:}" >> "$1/index.theme"
  done
}
theme_icones "$icones" "Pixel OS" Papirus
# Notre logo partout où LXQt montrerait le sien
for n in lxqt-about start-here start-here-lxqt lxqt desktop-environment-lxqt; do ln -s "$nous/symbole.svg" "$icones/apps/$n.svg"; done
# Thème sombre : mêmes applications, symboles clairs
cp -r "$icones/apps" "$icones/places" "$icones-barre/"
for n in lxqt-about start-here start-here-lxqt lxqt desktop-environment-lxqt; do ln -sf "$nous/symbole-clair.svg" "$icones-barre/apps/$n.svg"; done
theme_icones "$icones-barre" "Pixel OS (barre)" Papirus-Dark
# Son, réseau, batterie : LXQt les reteinte s'ils gardent leur classe de couleur, et Papirus les dessine pour une barre sombre
cd /usr/share/icons/Papirus/22x22/panel
for f in audio-volume*.svg network*.svg nm-*.svg battery*.svg bluetooth*.svg blueman*.svg \
  ../actions/media-eject.svg ../symbolic/devices/drive-*.svg ../symbolic/actions/system-shutdown-symbolic.svg; do
  for paire in "$icones:#2A323C" "$icones-barre:#E9EDF1"; do
    sed -E "/class=\"ColorScheme-Text\"/{s/fill:currentColor/fill:${paire#*:}/;s/class=\"ColorScheme-Text\"//}" "$f" > "${paire%:*}/apps/${f##*/}"
  done
done
cd "$ici"
# Nos icônes, dessinées comme dans nos menus, en trois familles. En cas d'échec, celles de Papirus restent.
python3 -I "$nous/ecrans/icones.py" "$icones" "$icones-barre" || echo "Nos icônes : celles de Papirus restent." >&2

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
renomme thunderbird "Courriel"
renomme lximage-qt "Photos"
renomme qterminal "Terminal"
[ ! -f "$nous/applications/qterminal.desktop" ] || sed -i "s/^Exec=qterminal\$/Exec=qterminal -e pixel-os-terminal/" "$nous/applications/qterminal.desktop"
renomme libreoffice-calc "Tableur"
renomme libreoffice-impress "Présentations"
renomme simple-scan "Numériser"
renomme org.gnome.Cheese "Appareil photo"
renomme screengrab "Capture d'écran"
renomme blueman-manager "Bluetooth"
renomme qpdfview "Lecteur PDF"
renomme vlc "Musique et vidéos"
# VLC est en Qt 5 : il prend police et dialogues dans nos réglages GTK, comme le reste du bureau.
vlc="env QT_QPA_PLATFORMTHEME=gtk3 vlc --no-qt-system-tray"
[ ! -f "$nous/applications/vlc.desktop" ] || sed -i "s|^Exec=/usr/bin/vlc|Exec=$vlc|" "$nous/applications/vlc.desktop"
renomme org.kde.discover "Logithèque"
renomme org.kde.kcalc "Calculatrice"
renomme system-config-printer "Imprimantes"
renomme pavucontrol-qt "Son"
renomme lxqt-config "Réglages"
# Nos Réglages à la place de ceux de LXQt, qui restent joignables depuis « Cet ordinateur »
[ ! -f "$nous/applications/lxqt-config.desktop" ] || sed -i -e 's/^Exec=.*/Exec=pixel-os-ecran reglages/' -e 's/^TryExec=.*/TryExec=pixel-os-ecran/' "$nous/applications/lxqt-config.desktop"
renomme lxqt-archiver "Archives (zip)"
renomme libreoffice-draw "Dessin (Draw)"
renomme libreoffice-math "Formules (Math)"
renomme qterminal-drop "Terminal déroulant"
renomme lxqt-config-appearance "Apparence détaillée"
renomme lxqt-config-session "Session et démarrage"
renomme lxqt-config-file-associations "Ouvrir avec…"
renomme lxqt-config-globalkeyshortcuts "Raccourcis clavier"
renomme lxqt-config-locale "Langue et région"
renomme xfce-wm-settings "Fenêtres"
renomme xfce-wmtweaks-settings "Fenêtres, plus"
renomme kvantummanager "Style des boutons"
renomme org.gnome.DejaDup "Sauvegarder mes documents"
renomme timeshift-gtk "Remettre le système comme avant"
renomme org.kde.kdeconnect.app "Mon téléphone"
renomme org.kde.isoimagewriter "Créer une clé USB"
for f in libreoffice-startcenter libreoffice-xsltfilter picom rofi rofi-theme-selector plank nm-tray lxqt-about lxqt-lockscreen lxqt-hibernate \
  lxqt-leave lxqt-logout lxqt-reboot lxqt-shutdown lxqt-suspend xfce-workspaces-settings compton display-im7.q16 \
  magnus onboard onboard-settings redshift redshift-gtk kcm_kdeconnect org.kde.kdeconnect-settings org.kde.kdeconnect.sms org.kde.kdeconnect.nonplasma
do copie "$f" "NoDisplay=true"; done

# Outils avancés : hors de vue pour un débutant. « Réglages > Outils avancés » les fait revenir
# (pixel-os outils). Un double-clic sur un PDF ou une archive les ouvre toujours.
mkdir -p "$nous/avances"
for f in qps qterminal qterminal-drop screengrab qpdfview lxqt-archiver libreoffice-draw libreoffice-math hplip vim zutty blueman-adapters \
  lxqt-admin-user lxqt-config-appearance lxqt-config-session lxqt-config-file-associations lxqt-config-globalkeyshortcuts \
  lxqt-config-locale xfce-wm-settings xfce-wmtweaks-settings kvantummanager
do
  [ -f "$nous/applications/$f.desktop" ] || copie "$f" "X-PixelOS=avance"
  [ -f "$nous/applications/$f.desktop" ] || continue
  mv "$nous/applications/$f.desktop" "$nous/avances/"
  copie "$f" "NoDisplay=true"
done
# Le logo en bas du menu ouvre notre page « À propos », pas celle de LXQt.
printf '#!/bin/sh\nexec pixel-os-ecran infos\n' > /usr/local/bin/lxqt-about
chmod +x /usr/local/bin/lxqt-about

# Réglages : un seul clic ouvre. Pour eux seuls ; le bureau et les fichiers gardent le double-clic, comme sous Windows.
mkdir -p "$reglages/clic-simple/lxqt"
printf '[General]\nsingle_click_activate=true\n' > "$reglages/clic-simple/lxqt/lxqt.conf"
printf '#!/bin/sh\nXDG_CONFIG_DIRS=%s:${XDG_CONFIG_DIRS:-/etc/xdg} exec /usr/bin/lxqt-config "$@"\n' "$reglages/clic-simple" > /usr/local/bin/lxqt-config
chmod +x /usr/local/bin/lxqt-config

# Dans Fichiers, clic droit sur une image : en copier le texte
mkdir -p "$nous/file-manager/actions"
cat > "$nous/file-manager/actions/pixel-os-texte.desktop" <<'FIN'
[Desktop Entry]
Type=Action
Name=Copier le texte de l'image
Icon=edit-copy
Profiles=une;

[X-Action-Profile une]
MimeTypes=image/*;
SelectionCount==1
Exec=pixel-os-ecran texte %f
FIN
# La liste des logiciels à ajouter suit les mises à jour, si elle est là
[ ! -f "$nous/logiciels.txt" ] || cp "$ici/../logiciels/liste.txt" "$nous/logiciels.txt"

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
lanceur photos "Photos" "sh $nous/ouvre-dossier PICTURES lximage-qt" lximage-qt lximage-qt "barre menu"
lanceur musique "Musique" "sh $nous/ouvre-dossier MUSIC $vlc" vlc elisa "barre menu"
lanceur videos "Vidéos" "sh $nous/ouvre-dossier VIDEOS $vlc" vlc vlc "barre menu"
lanceur camera "Appareil photo" cheese cheese cheese menu
lanceur scanner "Numériser" simple-scan simple-scan simple-scan menu
lanceur capture "Capturer l'écran" "pixel-os-ecran capture" pixel-os-ecran screengrab menu
lanceur imprimante "Imprimantes" system-config-printer system-config-printer system-config-printer menu
lanceur calculatrice "Calculatrice" kcalc kcalc accessories-calculator menu
lanceur logitheque "Logithèque" plasma-discover plasma-discover plasmadiscover "barre menu"
lanceur reglages "Réglages" "pixel-os-ecran reglages" pixel-os-ecran preferences-system barre
lanceur aide "Aide et contact" "xdg-open $nous/a-propos.html" xdg-open help-browser menu

# Apparence et fonds d'écran : dans le menu et dans les Réglages
reglage() { # fichier, nom, commande, icône
  printf '[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nIcon=%s\nCategories=Settings;DesktopSettings;Qt;LXQt;\n' \
    "$2" "$3" "$4" > "$nous/applications/$1.desktop"
}
reglage pixel-os-apparence "Apparence" "pixel-os apparence" preferences-desktop-theme
reglage pixel-os-theme "Clair ou sombre" "pixel-os theme" weather-clear-night
reglage pixel-os-couleur "Couleur" "pixel-os couleur" applications-graphics
reglage pixel-os-outils "Outils avancés" "pixel-os outils" applications-utilities
reglage pixel-os-vue "Aide à la vue" "pixel-os vue" preferences-desktop-accessibility
reglage pixel-os-energie "Énergie" "pixel-os energie" preferences-system-power
reglage pixel-os-fonds "Fonds d'écran" "pixel-os fonds" preferences-desktop-wallpaper
printf '[Desktop Entry]\nType=Application\nName=Applications\nExec=pixel-os-ecran applis\nIcon=%s/applis.svg\nNoDisplay=true\n' "$nous" > "$nous/applications/pixel-os-applis.desktop"

# Dock : les applications ouvertes s'y ajoutent toutes seules.
mkdir -p "$nous/dock"
for paire in applis:pixel-os-applis fichiers:pcmanfm-qt internet:brave-browser courriel:thunderbird plume:plume \
  photos:lximage-qt eid:eid-viewer logitheque:org.kde.discover aide:aide reglages:lxqt-config; do
  f=$nous/applications/${paire#*:}.desktop
  [ -f "$f" ] || f=/usr/share/applications/${paire#*:}.desktop
  [ "${paire%%:*}" != aide ] || f=$nous/menu/aide.desktop
  printf '[PlankDockItemPreferences]\nLauncher=file://%s\n' "$f" > "$nous/dock/${paire%%:*}.dockitem"
  ordre="${ordre:+$ordre, }'${paire%%:*}.dockitem'"
done
echo "[$ordre]" > "$nous/dock/ordre"

# Ce qui, en changeant, demande de refaire la barre de chacun à sa prochaine ouverture de session (pixel-os habillage)
cat "$reglages/lxqt/globalkeyshortcuts.conf" "$nous/ecrans/icones.py" "$nous/ecrans/familles.py" "$nous"/apparences/*/panel.conf "$nous"/apparences/*/barre.qss "$nous"/couleurs/*.sed "$themes"/Pixel-OS*/*.qss /usr/share/themes/Pixel-OS*/gtk-3.0/gtk.css "$kvantum"/* "$nous"/clavier/* | cksum > "$nous/habillage"

echo "Bureau installé. Redémarrez pour le voir."
