#!/bin/sh
# Fabrique pixel-os.iso, l'image à écrire sur une clé USB : ./cle-usb/fabriquer.sh
# C'est l'installateur officiel de Debian, avec nos réponses et Pixel OS à bord.
set -eu
cd "$(dirname "$0")/.."

# Pour changer de version : ces deux lignes (somme dans le SHA256SUMS de Debian).
version=13.8.0
somme=3770c7a54890f7574a68a8b402e553806a81d6bccfb379554caad3a9a857931e

debian=debian-$version-amd64-netinst.iso
for outil in xorriso cpio curl; do
  command -v $outil >/dev/null || { echo "Il manque $outil : sudo apt install $outil" >&2; exit 1; }
done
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

# Habillage : le noyau superpose cette seconde archive à celle de Debian.
xorriso -osirrox on -indev "$debian" -extract /install.amd/gtk/initrd.gz "$tmp/initrd.gz" 2>/dev/null
chmod u+w "$tmp/initrd.gz"
theme=usr/share/themes/Clearlooks/gtk-2.0
mkdir -p "$tmp/sus/$theme" "$tmp/sus/usr/share/graphics"
cp cle-usb/bandeau.png "$tmp/sus/usr/share/graphics/logo_debian.png"
zcat "$tmp/initrd.gz" | cpio -i --quiet --to-stdout $theme/gtkrc > "$tmp/gtkrc"
sed -e 's/#275e7e/#00e0bb/; s/#26475b/#00e0bb/; s/#ede9e3/#f3f6f5/; s/#efebe5/#f3f6f5/' \
  -e '/^\t\(fg\[SELECTED\]\|text\[ACTIVE\]\|text\[SELECTED\]\)/s/#ffffff/#000000/' "$tmp/gtkrc" > "$tmp/sus/$theme/gtkrc"
grep -q '#00e0bb' "$tmp/sus/$theme/gtkrc" || { echo "Le thème de l'installateur Debian a changé." >&2; exit 1; }
(cd "$tmp/sus" && find . | cpio -o -H newc --quiet | gzip) >> "$tmp/initrd.gz"

options="preseed/file=/cdrom/preseed.cfg locale=fr_BE.UTF-8 keymap=be vga=788 --- quiet"
cat > "$tmp/grub.cfg" <<FIN
if loadfont \$prefix/font.pf2; then
  set gfxmode=800x600
  set gfxpayload=keep
  insmod efi_gop
  insmod efi_uga
  insmod gfxterm
  terminal_output gfxterm
  set theme=/boot/grub/pixel-os.txt
fi
menuentry 'Installer Pixel OS' {
  linux /install.amd/vmlinuz $options
  initrd /install.amd/gtk/initrd.gz
}
FIN
cat > "$tmp/pixel-os.txt" <<'FIN'
title-text: ""
desktop-color: "black"
+ label { top = 25% left = 0 width = 100% align = "center" color = "white" text = "Pixel OS" }
+ boot_menu { left = 38% width = 40% top = 42% height = 25% item_color = "white" selected_item_color = "#00e0bb" }
+ label { top = 70% left = 0 width = 100% align = "center" color = "#9aa5a2" text = "Appuyez sur Enter pour commencer" }
FIN
cat > "$tmp/isolinux.cfg" <<FIN
path
prompt 0
timeout 0
default vesamenu.c32
menu title Pixel OS
menu background #ff000000
menu tabmsg
menu color screen 37;40 #ffffffff #ff000000 none
menu color title 1;37;40 #ffffffff #00000000 none
menu color sel 7;30;46 #ff000000 #ff00e0bb none
label pixel
  menu label Installer Pixel OS
  menu default
  kernel /install.amd/vmlinuz
  append initrd=/install.amd/gtk/initrd.gz $options
FIN

rm -f pixel-os.iso
xorriso -indev "$debian" -outdev pixel-os.iso -volid PIXEL_OS \
  -map "$tmp/pixel-os" /pixel-os -map cle-usb/preseed.cfg /preseed.cfg \
  -map "$tmp/initrd.gz" /install.amd/gtk/initrd.gz -map "$tmp/pixel-os.txt" /boot/grub/pixel-os.txt \
  -map "$tmp/grub.cfg" /boot/grub/grub.cfg -map "$tmp/isolinux.cfg" /isolinux/isolinux.cfg \
  -boot_image any replay
echo "Prêt : $(pwd)/pixel-os.iso"
