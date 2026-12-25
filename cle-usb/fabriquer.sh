#!/bin/sh
# Fabrique pixel-os.iso, l'image à écrire sur une clé USB : ./cle-usb/fabriquer.sh
# C'est l'installateur officiel de Debian, avec nos réponses et Pixel OS à bord.
set -eu
cd "$(dirname "$0")/.."

# Pour changer de version : ces deux lignes (somme dans le SHA256SUMS de Debian).
version=13.8.0
somme=3770c7a54890f7574a68a8b402e553806a81d6bccfb379554caad3a9a857931e

debian=debian-$version-amd64-netinst.iso
command -v xorriso >/dev/null || { echo "Il manque xorriso : sudo apt install xorriso" >&2; exit 1; }
# Une ancienne version de Debian quitte « release » pour « archive ».
[ -f "$debian" ] ||
  curl -fLo "$debian" "https://cdimage.debian.org/cdimage/release/$version/amd64/iso-cd/$debian" ||
  curl -fLo "$debian" "https://cdimage.debian.org/cdimage/archive/$version/amd64/iso-cd/$debian"
echo "$somme  $debian" | sha256sum -c - ||
  { echo "Image Debian abîmée : supprimez $debian puis relancez." >&2; exit 1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/pixel-os"
cp -r installer.sh LICENSE systeme bureau plume infos plymouth "$tmp/pixel-os/"

options="preseed/file=/cdrom/preseed.cfg locale=fr_BE.UTF-8 keymap=be vga=788 --- quiet"
cat > "$tmp/grub.cfg" <<FIN
if loadfont \$prefix/font.pf2; then
  set gfxmode=800x600
  set gfxpayload=keep
  insmod efi_gop
  insmod efi_uga
  insmod gfxterm
  terminal_output gfxterm
fi
menuentry 'Installer Pixel OS' {
  linux /install.amd/vmlinuz $options
  initrd /install.amd/gtk/initrd.gz
}
FIN
cat > "$tmp/isolinux.cfg" <<FIN
path
prompt 0
timeout 0
default vesamenu.c32
menu title Pixel OS
menu color title 1;37;40 #ffffffff #00000000 none
menu color sel 7;30;46 #ff000000 #ff00e0bf all
label pixel
  menu label Installer Pixel OS
  menu default
  kernel /install.amd/vmlinuz
  append initrd=/install.amd/gtk/initrd.gz $options
FIN

rm -f pixel-os.iso
xorriso -indev "$debian" -outdev pixel-os.iso -volid PIXEL_OS \
  -map "$tmp/pixel-os" /pixel-os -map cle-usb/preseed.cfg /preseed.cfg \
  -map "$tmp/grub.cfg" /boot/grub/grub.cfg -map "$tmp/isolinux.cfg" /isolinux/isolinux.cfg \
  -boot_image any replay
echo "Prêt : $(pwd)/pixel-os.iso"
