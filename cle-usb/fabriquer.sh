#!/bin/sh
# Fabrique pixel-os.iso, l'image à écrire sur une clé USB : sudo ./cle-usb/fabriquer.sh
# La clé contient Pixel OS déjà installé : elle le copie tel quel, sans Internet ni question.
# À lancer sur une Debian ou Ubuntu, avec 15 Go libres. Le dossier travail/ peut être supprimé ensuite.
set -eu
cd "$(dirname "$0")/.."
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
for outil in debootstrap mksquashfs xorriso curl; do
  command -v $outil >/dev/null || { echo "Il manque $outil : sudo apt install debootstrap debian-archive-keyring squashfs-tools xorriso curl" >&2; exit 1; }
done
# Sans ces clés, debootstrap ne vérifierait pas la signature de Debian.
[ -f /usr/share/keyrings/debian-archive-keyring.gpg ] ||
  { echo "Il manque les clés de Debian : sudo apt install debian-archive-keyring" >&2; exit 1; }
[ ! -e travail ] || { echo "Le dossier travail/ existe déjà : supprimez-le puis relancez." >&2; exit 1; }
# Montages privés : ils disparaissent avec ce script, même s'il est interrompu.
[ -n "${PIXEL_OS_ISOLE:-}" ] || PIXEL_OS_ISOLE=1 exec unshare -m "./cle-usb/$(basename "$0")"

# L'image officielle de Debian fournit le démarrage signé (Secure Boot).
# Pour changer de version : ces deux lignes (somme dans le SHA256SUMS de Debian).
version=13.8.0
somme=3770c7a54890f7574a68a8b402e553806a81d6bccfb379554caad3a9a857931e
debian=debian-$version-amd64-netinst.iso
# Une ancienne version de Debian quitte « release » pour « archive ».
[ -f "$debian" ] ||
  curl -fLo "$debian" "https://cdimage.debian.org/cdimage/release/$version/amd64/iso-cd/$debian" ||
  curl -fLo "$debian" "https://cdimage.debian.org/cdimage/archive/$version/amd64/iso-cd/$debian"
echo "$somme  $debian" | sha256sum -c - ||
  { echo "Image Debian abîmée : supprimez $debian puis relancez." >&2; exit 1; }

r=travail/racine
dans() { chroot $r /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root LC_ALL=C.UTF-8 \
  DEBIAN_FRONTEND=noninteractive http_proxy="${http_proxy:-}" https_proxy="${https_proxy:-}" "$@"; }

echo "== Debian =="
mkdir -p travail/live
debootstrap --include=ca-certificates trixie $r http://deb.debian.org/debian
cat > $r/etc/apt/sources.list <<'FIN'
deb http://deb.debian.org/debian trixie main
deb http://deb.debian.org/debian trixie-updates main
deb http://security.debian.org/debian-security trixie-security main
FIN
mount -t proc proc $r/proc
mount -t sysfs sysfs $r/sys
mount --rbind /dev $r/dev
cp /etc/resolv.conf $r/etc/
# Aucun service ne démarre pendant la fabrication.
printf '#!/bin/sh\nexit 101\n' > $r/usr/sbin/policy-rc.d
chmod +x $r/usr/sbin/policy-rc.d
echo pixel-os > $r/etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 pixel-os\n' > $r/etc/hosts
dans apt-get update
dans apt-get install -y --no-install-recommends linux-image-amd64 initramfs-tools live-boot sudo \
  squashfs-tools fdisk dosfstools e2fsprogs efibootmgr cryptsetup-initramfs

echo "== Pixel OS =="
mkdir -p $r/opt/pixel-os
cp -r installer.sh LICENSE version systeme logiciels bureau belgique bienvenue plume infos maj plymouth $r/opt/pixel-os/
dans sh /opt/pixel-os/installer.sh
# Après nos modules : ils lanceraient update-grub, impossible sans vrai disque.
echo 'grub-efi-amd64 grub2/force_efi_extra_removable boolean true' | dans debconf-set-selections
dans apt-get install -y --no-install-recommends grub-efi-amd64 grub-efi-amd64-signed shim-signed grub-pc-bin

# Pix tout de suite, sans menu : la clé n'installe qu'un seul système. Échap pendant 2 s le montre.
printf 'GRUB_TIMEOUT_STYLE=hidden\nGRUB_TIMEOUT=2\n' > $r/etc/default/grub.d/pixel-os-menu.cfg

# Compte de base, session ouverte d'office : identifiant pixel, mot de passe pixel.
dans useradd -m -s /bin/bash -c "Pixel OS" -G sudo,audio,video,plugdev,netdev,lpadmin,cdrom,dip pixel
echo pixel:pixel | dans chpasswd
printf '[Autologin]\nUser=pixel\nSession=lxqt\n' > $r/etc/sddm.conf.d/pixel-os-session.conf
# Chaque ordinateur recevra son propre identifiant.
: > $r/etc/machine-id

echo "== Image =="
cp $r/boot/vmlinuz-* travail/live/vmlinuz
cp $r/boot/initrd.img-* travail/live/initrd
cp cle-usb/installe maj/menu/choix.png maj/menu/choix.txt travail/live/
# Langues gardées dans les logiciels : celles de Belgique, l'anglais et quelques langues parlées ici.
# Les autres pèsent lourd ; elles reviennent à la mise à jour ou à la réinstallation d'un logiciel.
langues='fr|nl|de|en|it|es|pt|ar|tr|pl|ro|uk'
(cd $r && find usr/share/locale opt/brave.com/brave/locales opt/Plume/locales usr/share/man usr/share/help usr/share/qt5/translations usr/share/qt6/translations \
  -mindepth 1 -maxdepth 1 \( -type d -o -name '*.pak' -o -name '*.qm' \) |
  grep -vE "/(($langues)([-_@.][^/]*)?|man[0-9][^/]*|C)\$|_($langues)(_[A-Z]+)?\.qm\$|/qtwebengine_locales\$") > travail/exclus
# Sans le noyau ni son initrd, déjà à côté : cle-usb/installe les remet en place. GitHub limite l'image à 2 Gio.
mksquashfs $r travail/live/filesystem.squashfs -one-file-system -comp zstd -Xcompression-level 19 -b 1M -no-progress \
  -ef travail/exclus -wildcards -e 'var/lib/apt/lists/*' 'var/cache/apt/*.bin' 'var/cache/apt/archives/*.deb' \
  'opt/pixel-os/plume/*.deb' usr/sbin/policy-rc.d etc/resolv.conf 'tmp/*' 'var/tmp/*' 'boot/vmlinuz-*' 'boot/initrd.img-*'

commun='quiet splash loglevel=3 vt.global_cursor_default=0'
options="boot=live $commun systemd.run_success_action=none systemd.run=/run/live/medium/live/installe"
# À l'essai, rien ne doit changer sur l'ordinateur. Sans live-media, la clé se cherche aussi sur les disques internes
# et répare au passage un Linux mal éteint. Réservé à l'essai : une clé renommée ne le trouverait pas.
# Tout vit en mémoire : les mises à jour automatiques la rempliraient pour rien.
essai="boot=live live-media=/dev/disk/by-label/PIXEL_OS $commun systemd.mask=apt-daily.timer systemd.mask=apt-daily-upgrade.timer systemd.mask=pixel-os-flatpak.timer systemd.mask=pixel-os-maj.timer"
# Avec Secure Boot, seule la police intégrée à GRUB est acceptée ; sans elle, le menu perd son décor.
cat > travail/grub.cfg <<FIN
if loadfont unicode; then decor=oui; elif loadfont \$prefix/font.pf2; then decor=oui; fi
if [ "\$decor" = oui ]; then
  set gfxmode=800x600
  set gfxpayload=keep
  insmod efi_gop
  insmod efi_uga
  insmod gfxterm
  insmod png
  terminal_output gfxterm
  set theme=/boot/grub/pixel-os.txt
fi
menuentry 'Installer Pixel OS' {
  linux /live/vmlinuz $options
  initrd /live/initrd
}
menuentry 'Essayer sans installer' {
  linux /live/vmlinuz $essai
  initrd /live/initrd
}
menuentry 'Installer et chiffrer' {
  linux /live/vmlinuz $options pixel-os.chiffre
  initrd /live/initrd
}
FIN
cat > travail/pixel-os.txt <<'FIN'
title-text: ""
desktop-image: "/isolinux/menu.png"
desktop-color: "black"
+ boot_menu { left = 35% width = 40% top = 73% height = 16% item_height = 24 item_spacing = 2 item_color = "#9aa5b1" selected_item_color = "#00e0bb" }
FIN
cat > travail/isolinux.cfg <<FIN
path
prompt 0
timeout 0
default vesamenu.c32
menu resolution 800 600
menu title
menu background menu.png
menu tabmsg
menu width 30
menu margin 0
menu rows 3
menu hshift 38
menu vshift 26
menu color screen 37;40 #00000000 #00000000 none
menu color border 37;40 #00000000 #00000000 none
menu color title 37;40 #00000000 #00000000 none
menu color sel 7;36;40 #ff00e0bb #00000000 none
menu color unsel 37;40 #ff9aa5b1 #00000000 none
label pixel
  menu label Installer Pixel OS
  menu default
  kernel /live/vmlinuz
  append initrd=/live/initrd $options
label essai
  menu label Essayer sans installer
  kernel /live/vmlinuz
  append initrd=/live/initrd $essai
label chiffre
  menu label Installer et chiffrer
  kernel /live/vmlinuz
  append initrd=/live/initrd $options pixel-os.chiffre
FIN
[ ! -e pixel-os.iso ] || mv pixel-os.iso travail/ancienne.iso
# Joliet : sans lui, Windows voit _DISK au lieu de .disk, et une copie faite sous Windows ne démarre pas.
xorriso -indev "$debian" -outdev pixel-os.iso -volid PIXEL_OS -joliet on \
  -rm_r /install /install.amd /pool /dists /doc /css /pics /firmware /debian '/README*' /md5sum.txt -- \
  -map travail/live /live -map cle-usb/menu.png /isolinux/menu.png -map LICENSE /LICENSE \
  -map travail/pixel-os.txt /boot/grub/pixel-os.txt -map travail/grub.cfg /boot/grub/grub.cfg \
  -map travail/isolinux.cfg /isolinux/isolinux.cfg \
  -boot_image any replay
echo "Prêt : $(pwd)/pixel-os.iso"
