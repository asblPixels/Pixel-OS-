#!/bin/bash
# Un PC virtuel pour essayer la clé : essais/vm.sh DOSSIER bios|uefi|secure cle|disque [image.iso]
# Le DOSSIER garde le disque (64 Go, vide au départ) d'une fois à l'autre. Il faut qemu-system-x86 et ovmf.
# MEMOIRE=2048 essais/vm.sh … donne 2 Go de mémoire au lieu de 3.
# Ensuite : essais/vm.py DOSSIER photo|touche|ecritures|eteindre|quitter
set -eu
iso=$(realpath -m "${4:-pixel-os.iso}")
mkdir -p "$1"; cd "$1"
[ -f disque.raw ] || truncate -s 64G disque.raw
rm -f mon.sock
o=(-machine q35 -m "${MEMOIRE:-3072}" -smp 2)
if [ -w /dev/kvm ]; then o+=(-cpu host -accel kvm); else o+=(-cpu SandyBridge -accel "tcg,thread=multi,tb-size=512"); fi
case $2 in
  uefi) code=OVMF_CODE_4M.fd vars=OVMF_VARS_4M.fd ;;
  secure) code=OVMF_CODE_4M.secboot.fd vars=OVMF_VARS_4M.ms.fd
    o+=(-machine q35,smm=on -global driver=cfi.pflash01,property=secure,value=on) ;;
esac
if [ "$2" != bios ]; then
  [ -f "vars-$2.fd" ] || cp "/usr/share/OVMF/$vars" "vars-$2.fd"
  o+=(-drive "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/$code" -drive "if=pflash,format=raw,file=vars-$2.fd")
fi
[ "$3" != cle ] || o+=(-device qemu-xhci -drive "if=none,id=k,format=raw,readonly=on,file=$iso" -device usb-storage,drive=k,bootindex=0)
setsid -f qemu-system-x86_64 "${o[@]}" -drive if=none,id=d,file=disque.raw,format=raw,cache=unsafe \
  -device ide-hd,drive=d,bus=ide.0,bootindex=1 -nic user,model=e1000 -vga std -display none \
  -monitor unix:mon.sock,server,nowait -serial file:serie.log > qemu.log 2>&1
