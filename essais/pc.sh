#!/bin/bash
# Installe Pixel OS sur un faux PC et vérifie que rien d'autre n'a bougé : sudo essais/pc.sh CAS image.iso DOSSIER
#   CAS : vide-bios vide-secure deux-go windows ubuntu ubuntu-plein chiffre chiffre-windows
# Le DOSSIER reçoit les photos et bilan.txt. Prévu pour les machines de GitHub (essais.yml) : il faut /dev/kvm.
set -euo pipefail
cas=$1 iso=$(realpath "$2"); mkdir -p "$3"; sortie=$(realpath "$3")
ici=$(cd "$(dirname "$0")" && pwd)
pc=$(mktemp -d); mode=uefi autre='' defaut=0
case $cas in
  vide-bios) mode=bios ;;
  vide-secure) mode=secure ;;
  deux-go) export MEMOIRE=2048 ;;
  windows | ubuntu) autre=$cas ;;
  ubuntu-plein) autre=ubuntu ;;
  chiffre) mode=secure ;;
  chiffre-windows) autre=windows ;;
  *) sed -n '2,4s/^# *//p' "$0" >&2; exit 2 ;;
esac
note() { echo "$*" | tee -a "$sortie/bilan.txt"; }
juge() { local quoi=$1; shift; if "$@" >/dev/null 2>&1; then note "✅ $quoi"; else note "❌ $quoi"; defaut=1; fi; }
vm() { "$ici/vm.py" "$pc" "$@"; }
photo() { vm photo "$sortie/$cas-$1.png" || true; }
vit() { pgrep -f 'file=disque.raw' >/dev/null; }
lance() { "$ici/vm.sh" "$pc" "$mode" "$@"; sleep 15; }
arrete() { vm "$1" 2>/dev/null || true; for _ in $(seq 60); do vit || return 0; sleep 1; done; pkill -f 'file=disque.raw' || true; sleep 2; }
empreintes() { boucle=$(losetup -fP --show "$pc/disque.raw"); udevadm settle; for p in 1 2 3; do sha256sum < "${boucle}p$p"; done; losetup -d "$boucle"; }

truncate -s 64G "$pc/disque.raw"
if [ -n "$autre" ]; then
  # Un démarrage, des documents, et de la place libre ou non. Son programme de démarrage dit son nom, pour le voir.
  place=8GiB; [ "$cas" != ubuntu-plein ] || place=55GiB
  printf 'label: gpt\nsize=300MiB,type=uefi\nsize=1GiB,type=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7\nsize=%s,type=%s\n' \
    "$place" "$([ $autre = windows ] && echo EBD0A0A2-B9E5-4433-87C0-68B6B72699C7 || echo linux)" | sfdisk -q "$pc/disque.raw"
  b=$(losetup -fP --show "$pc/disque.raw"); udevadm settle; m=$(mktemp -d)
  mkfs.vfat -F 32 "${b}p1" >/dev/null; mkfs.vfat -F 32 -n DONNEES "${b}p2" >/dev/null
  if [ $autre = windows ]; then mkfs.ntfs -Q -q -L Windows "${b}p3"; else mkfs.ext4 -qF "${b}p3"; fi
  mount "${b}p3" "$m"
  if [ $autre = windows ]; then mkdir -p "$m/Windows/System32" "$m/Users/Test/Pictures"
  printf 'une photo' > "$m/Users/Test/Pictures/Été à Mons.jpg"
  else mkdir -p "$m/etc" "$m/usr/lib" "$m/boot/grub"; printf 'NAME="Ubuntu"\nPRETTY_NAME="Ubuntu 24.04.3 LTS"\nID=ubuntu\n' | tee "$m/etc/os-release" > "$m/usr/lib/os-release"; fi
  head -c 300M /dev/urandom > "$m/photos.bin"; umount "$m"
  printf 'echo "=== %s A DEMARRE ==="\nsleep 9999\n' "${autre^^}" > "$pc/g.cfg"
  grub-mkstandalone -O x86_64-efi -o "$pc/g.efi" "boot/grub/grub.cfg=$pc/g.cfg"
  mount "${b}p1" "$m"
  if [ $autre = windows ]; then install -D "$pc/g.efi" "$m/EFI/Microsoft/Boot/bootmgfw.efi"
  else install -D "$pc/g.efi" "$m/EFI/ubuntu/shimx64.efi"; cp "$pc/g.efi" "$m/EFI/ubuntu/grubx64.efi"
    printf 'search.fs_uuid %s root\nset prefix=($root)/boot/grub\nconfigfile $prefix/grub.cfg\n' "$(blkid -s UUID -o value "${b}p3")" > "$m/EFI/ubuntu/grub.cfg"; fi
  umount "$m"; losetup -d "$b"
  empreintes > "$pc/avant"
fi

lance cle "$iso"; photo 1-menu
secret() { vm touche q w e r t y 1 2 semicolon ret; } # les mêmes touches partout, quel que soit le clavier
case $cas in chiffre*) vm touche down down; photo 1-menu-chiffrer ;; esac
vm touche ret
[ "$cas" != chiffre ] || sleep 75
if [ -n "$autre" ]; then
  sleep 75; photo 2-question; vm touche 1 ret; sleep 20
  if [ "$cas" = ubuntu-plein ]; then
    photo 3-apres-le-1; note "Écritures sur le disque : $(vm ecritures)"
    juge "sans place, le 1 n'écrit rien" [ "$(vm ecritures)" = wr_bytes=0 ]
    arrete quitter; juge "partitions identiques" diff "$pc/avant" <(empreintes); exit $defaut
  fi
fi
case $cas in chiffre*)
  photo 2-choisir; vm touche a b c ret; sleep 2; photo 2-trop-court
  secret; sleep 2; photo 2-encore; secret ;;
esac
debut=$(date +%s)
for n in $(seq 180); do vit || break; [ $((n % 30)) != 5 ] || photo 3-installation; sleep 5; done
if vit; then photo 4-bloque; note "❌ l'installation ne finit pas en 15 minutes"; arrete quitter; exit 1; fi
note "✅ installation finie, puis PC éteint ($((($(date +%s) - debut) / 60)) min)"
[ -z "$autre" ] || juge "les trois partitions de $autre sont identiques au bit près" diff "$pc/avant" <(empreintes)

# Ce qui se lance tout seul à l'ouverture de la session, comme un programme de la personne.
glisse() { # programme d'essai, attente
  local b m; b=$(losetup -fP --show "$pc/disque.raw"); udevadm settle; m=$(mktemp -d); mount "$(blkid -t LABEL=pixel-os -o device "$b"p*)" "$m"
  install -m 755 "$ici/$1" "$m/usr/local/bin/essai"; mkdir -p "$m/etc/xdg/autostart"
  printf '[Desktop Entry]\nType=Application\nName=Essai\nExec=sh -c "sleep %s; exec /usr/local/bin/essai"\n' "$2" > "$m/etc/xdg/autostart/essai.desktop"
  umount "$m"; losetup -d "$b"
}
case $cas in vide-bios) glisse capture.sh 60 ;; deux-go) glisse memoire.py 90 ;; windows) glisse recupere.sh 60 ;; esac # mémoire pleine ; photo à reprendre à Windows
lance disque; photo 5-demarrage
case $cas in chiffre*) sleep 20; photo 5-mot-de-passe; secret ;; esac
sleep 120; photo 6-bureau; sleep 60; photo 7-bureau
if [ "$cas" = deux-go ]; then for n in 1 2 3 4; do sleep 45; photo "7-memoire-$n"; done; fi
arrete eteindre
if [ -n "$autre" ]; then "$ici/vm.sh" "$pc" "$mode" disque; sleep 7; photo 8-menu; vm touche end ret; sleep 8; photo 9-autre-systeme; arrete quitter; # le menu n'attend que 10 s
  fi

# Ce que le système a noté pendant son premier allumage.
b=$(losetup -fP --show "$pc/disque.raw"); udevadm settle
racine=$(blkid -t LABEL=pixel-os -o device "$b"p* | head -n 1); m=$(mktemp -d)
case $cas in chiffre*) # seul le noyau se lit ; le reste est fermé, et le journal avec
  juge "disque chiffré" blkid -t TYPE=crypto_LUKS -o device "$b"p*
  mount -o ro,noload "$racine" "$m"; note "Lisible sans mot de passe : $(ls "$m" | tr '\n' ' ')"; umount "$m"
  coffre=$(blkid -t TYPE=crypto_LUKS -o device "$b"p*)
  # Les touches tapées donnent un mot ou l'autre, selon le clavier que Pix a compris.
  for essai in 'belge:azerty&ém' 'belge, chiffres:azerty12m' 'américain:qwerty12;'; do
    if printf %s "${essai#*:}" | cryptsetup open --key-file - "$coffre" essai-pixel 2>/dev/null; then note "Clavier du mot de passe : ${essai%%:*}"; break; fi
  done
  mount -o ro,noload /dev/mapper/essai-pixel "$m"
  juge "le PC chiffré s'est ouvert jusqu'à la session" grep -rqs . "$m/home/pixel/.config/pixel-os"
  umount "$m"; cryptsetup close essai-pixel
  losetup -d "$b"; exit $defaut ;;
esac
mount -o ro,noload "$racine" "$m"
juge "version $(cat "$ici/../version")" diff "$ici/../version" "$m/opt/pixel-os/version"
juge "session ouverte" grep -rqs . "$m/home/pixel/.config/pixel-os"
journalctl -D "$m/var/log/journal" -p err --no-pager > "$sortie/$cas-erreurs.txt" 2>/dev/null || true
journalctl -D "$m/var/log/journal" --no-pager 2>/dev/null | grep -E 'Failed to start|dumped core|Out of memory' | sort -u > "$sortie/$cas-pannes.txt" || true
note "Journal : $(journalctl -D "$m/var/log/journal" --no-pager 2>/dev/null | wc -l) lignes. Services en échec ou programmes plantés :"
note "$(sed 's/^.* pixel-os //' "$sortie/$cas-pannes.txt" | sort -u | head -n 20)"
if [ "$cas" = vide-bios ]; then note "$(cat "$m/var/tmp/essai-capture.txt")"; juge "film et texte d'image prêts" grep -q "film : oui" "$m/var/tmp/essai-capture.txt"; fi
if [ "$cas" = windows ]; then note "$(cat "$m/var/tmp/essai-windows.txt")"; juge "photo de Windows récupérée" grep -qx 'une photo' "$m/home/pixel/Images/Été à Mons.jpg"; juge "Windows toujours identique" diff "$pc/avant" <(empreintes); fi
if [ "$cas" = deux-go ]; then note "$(cat "$m/var/tmp/essai-memoire.txt")"; juge "mémoire pleine : jamais plus de 5 s sans réponse" grep -q 'OK$' "$m/var/tmp/essai-memoire.txt"; fi
umount "$m"; losetup -d "$b"
exit $defaut
