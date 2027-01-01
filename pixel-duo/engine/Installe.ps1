# Script d'installation de Pixel OS, avec le démarrage depuis le disque de Windows (« duo »).
# Copie de cle-usb/installe du dépôt Pixel-OS- : les deux doivent rester identiques.
$PixelInstaller = @'
#!/bin/sh
# Lancé par la clé : copie Pixel OS sur l'ordinateur, sans question ni Internet.
# Deux exceptions : le disque contient déjà quelque chose (Windows, un autre Linux, des documents), ou il y a plusieurs
# disques internes. Deviner effacerait peut-être des photos.
set -eu
etape="préparation"
dis() { plymouth display-message --text="$1" || true; }
barre() { plymouth system-update --progress="$1" || true; }
arret() {
  [ $? = 0 ] && return
  dis "Installation arrêtée ($etape). Aide Pixel's : +32 456 96 03 28"
  sleep infinity
}
trap arret EXIT

barre 1
dis "Préparation du disque"
udevadm settle
cle=$(findmnt -nro SOURCE /run/live/medium)
# Sans clé : Pixel Duo a copié l'image sur une partition HOPINSTALL, à côté de Windows, et libéré de la place.
# Le choix est déjà fait sous Windows : uniquement cette place vide, sur ce disque, sans jamais rien effacer.
duo=
[ "$(blkid -p -s LABEL -o value "$cle")" != HOPINSTALL ] || duo=oui
cle=$(lsblk -nro PKNAME "$cle" | grep . || basename "$cle")
# Disques internes d'au moins 15 Go, jamais la clé ni un disque USB.
disques=$(lsblk -dbno NAME,TYPE,RM,RO,SIZE,TRAN | awk -v cle="$cle" \
  '$2=="disk" && $3==0 && $4==0 && $5>=15e9 && $6!="usb" && $1!=cle && $1!~/^(zram|loop|nbd)/ {print $1}')
[ -z "$duo" ] || disques=$cle
etape="aucun disque interne trouvé"
[ -n "$disques" ]

# Plus grande place libre d'un disque : premier secteur et nombre de secteurs, alignés sur 1 Mio.
# sfdisk -F affiche toujours : premier secteur, dernier secteur, nombre, taille.
place_libre() {
  LC_ALL=C sfdisk -qF "/dev/$1" 2>/dev/null | awk -v m=$((1048576 / $(blockdev --getss "/dev/$1"))) '
    $1 ~ /^[0-9]+$/ { d = int(($1 + m - 1) / m) * m; n = int(($2 + 1 - d) / m) * m; if (n > max) { max = n; debut = d } }
    END { if (max) printf "%d %d\n", debut, max }'
}
# Ce qu'un disque contient déjà, à garder ou non. Rien : vide, ou seulement de quoi démarrer (UEFI, réserve de Windows,
# BIOS, mémoire d'échange). Une partition au contenu inconnu compte : elle est peut-être chiffrée.
contenu() {
  la=$(lsblk -nPo TYPE,FSTYPE,PARTTYPE "/dev/$1" | grep -viE ' FSTYPE="swap"|TYPE="(disk|lvm|crypt)" FSTYPE=""|"(c12a7328-f81f-11d2-ba4b-00a0c93ec93b|e3c9e316-0b5c-4db8-817d-f92df00215ae|21686148-6449-6e6f-744e-656564454649|0xef|0x5|0xf|0x85)"' || true)
  case $la in
    '') ;;
    *ntfs*|*BitLocker*) echo Windows ;;
    *) if lsblk -nro LABEL "/dev/$1" | grep -qx pixel-os; then echo "Pixel OS"; else echo "l'autre système"; fi ;;
  esac
}
# Un choix par ligne : garder ce qui est là (récents PC, au moins 25 Go vides à côté) ou tout effacer.
choix='' textes='' occupes=' ' n=0
propose() { n=$((n + 1)); choix="$choix$2 $3
"; textes="$textes$n = $1     "; }
for d in $disques; do
  quoi=$(contenu "$d")
  [ -n "$quoi" ] || continue
  occupes="$occupes$d "
  libre=$(place_libre "$d")
  octets=$((${libre#* } + 0)); octets=$((octets * $(blockdev --getss "/dev/$d")))
  if [ -d /sys/firmware/efi ] && [ "$(blkid -p -s PTTYPE -o value "/dev/$d")" = gpt ] && [ $octets -ge 25000000000 ]; then
    propose "garder $quoi ($((octets / 1000000000)) Go libres)" garde "$d"
  fi
done
# La notice dit « tapez 1 pour garder » : le 1 ne doit jamais effacer un disque occupé.
if [ -z "$duo" ] && [ "$occupes" != ' ' ] && [ $n = 0 ]; then n=1; choix='
'; fi
for d in $([ -n "$duo" ] || echo "$disques"); do
  nom=$(lsblk -dno SIZE,MODEL "/dev/$d" | awk '{$1=$1; print}')
  case $(contenu "$d") in '') ;; "l'autre"*) nom="$nom et son autre système" ;; *) nom="$nom et son $(contenu "$d")" ;; esac
  propose "effacer $nom" efface "$d"
done
retenu=$(echo "$choix" | head -n 1)
if [ -n "$duo" ]; then
  etape="pas assez de place libre à côté de Windows, rien n'a été modifié"
  [ "${retenu% *}" = garde ]
fi
# Jamais d'effacement sans demander si le disque est occupé, ou s'il y en a plusieurs.
if [ $n -gt 1 ]; then
  etape="choix du disque"
  case "$occupes|$choix" in
    *garde*) question="Garder ou effacer ? Tapez le numéro puis Enter :" ;;
    " |"*) question="Quel disque effacer ? Tapez son numéro puis Enter :" ;;
    *) question="Pas de place à côté : éteignez pour tout garder, ou tapez le numéro puis Enter :" ;;
  esac
  dis "$textes"
  retenu=
  while [ -z "$retenu" ]; do
    numero=$(plymouth ask-question --prompt="$question" |
      sed "s/[&!]/1/;s/é\\|@/2/;s/[\"#]/3/;s/['\$]/4/;s/[(%]/5/" | tr -cd 1-9) # touches du haut d'un clavier belge, sans ou avec Maj
    retenu=$(echo "$choix" | sed -n "${numero:-99}p")
  done
fi
mode=${retenu% *}
disque=/dev/${retenu#* }

# « Installer et chiffrer » au menu de la clé. Le mot de passe se choisit avant de toucher au disque.
chiffre=$(grep -ow pixel-os.chiffre /proc/cmdline || true)
if [ -n "$chiffre" ]; then
  etape="mot de passe du disque"
  aide="Choisissez-le : 8 signes au moins. Notez-le : sans lui, vos documents sont perdus."
  while :; do
    dis "$aide"
    passe=$(plymouth ask-for-password)
    [ ${#passe} -ge 8 ] || { aide="Trop court. Il faut 8 signes au moins."; continue; }
    dis "Encore une fois, pour vérifier"
    [ "$(plymouth ask-for-password)" != "$passe" ] || break
    aide="Les deux ne sont pas pareils. Recommencez."
  done
fi

etape="préparation du disque"
barre 3
dis "Préparation du disque"
id_esp=$(cat /proc/sys/kernel/random/uuid)
id_racine=$(cat /proc/sys/kernel/random/uuid)
id_noyau=$(cat /proc/sys/kernel/random/uuid) # chiffré : le noyau reste lisible, à part, pour pouvoir demander le mot de passe
if [ "$mode" = garde ]; then
  # Uniquement dans la place vide : aucune partition existante n'est déplacée, réduite ni réutilisée.
  libre=$(place_libre "${disque#/dev/}")
  debut=${libre% *}
  esp=$((512 * 1048576 / $(blockdev --getss "$disque")))
  {
    printf 'start=%d, size=%d, type=uefi, uuid=%s\n' "$debut" $esp "$id_esp"
    [ -z "$chiffre" ] || { printf 'start=%d, size=%d, type=linux, uuid=%s\n' $((debut + esp)) $((esp * 2)) "$id_noyau"; esp=$((esp * 3)); }
    printf 'start=%d, size=%d, type=linux, uuid=%s\n' $((debut + esp)) $((${libre#* } - esp)) "$id_racine"
  } |
    sfdisk -q --append --wipe never --wipe-partitions always ${duo:+--no-reread} "$disque"
  # Le disque sert déjà à l'installation : le système ne relit pas toute sa table, il faut lui montrer les nouvelles.
  [ -z "$duo" ] || partx -u "$disque" || true
else
  # Démarre sur les anciens PC (BIOS) comme sur les récents (UEFI).
  sfdisk -q --wipe always --wipe-partitions always "$disque" <<FIN
label: gpt
size=1MiB, type=21686148-6449-6E6F-744E-656564454649
size=512MiB, type=uefi, uuid=$id_esp${chiffre:+
size=1GiB, type=linux, uuid=$id_noyau}
type=linux, uuid=$id_racine
FIN
fi
udevadm settle
esp=$(readlink -e "/dev/disk/by-partuuid/$id_esp")
racine=$(readlink -e "/dev/disk/by-partuuid/$id_racine")
mkfs.vfat -F 32 "$esp"
if [ -n "$chiffre" ]; then
  coffre=$racine
  # 256 Mo pour vérifier le mot de passe : il doit s'ouvrir aussi sur un PC de 2 Go.
  printf %s "$passe" | cryptsetup luksFormat -q --type luks2 --pbkdf-memory 262144 --key-file - "$coffre"
  printf %s "$passe" | cryptsetup open --allow-discards --key-file - "$coffre" pixel-os
  unset passe
  racine=/dev/mapper/pixel-os
fi
mkfs.ext4 -qF -L pixel-os "$racine"
cible=/mnt
mount "$racine" $cible
if [ -n "$chiffre" ]; then
  noyaux=$(readlink -e "/dev/disk/by-partuuid/$id_noyau")
  mkfs.ext4 -qF -L pixel-os "$noyaux"
  mkdir $cible/boot
  mount "$noyaux" $cible/boot
fi

etape="copie du système"
dis "Copie du système"
echec=/run/copie-echouee
{ stdbuf -oL unsquashfs -f -percentage -d $cible /run/live/medium/live/filesystem.squashfs || touch $echec; } |
  while read -r p; do
    case $p in ''|*[!0-9]*) ;; *) barre $((5 + p * 85 / 100)) ;; esac # il écrit aussi des phrases
  done
[ ! -e $echec ]
# Le noyau n'est qu'une fois sur la clé, à côté du système (voir fabriquer.sh).
noyau=$(ls $cible/lib/modules)
cp /run/live/medium/live/vmlinuz "$cible/boot/vmlinuz-$noyau"
cp /run/live/medium/live/initrd "$cible/boot/initrd.img-$noyau"
chmod 644 "$cible/boot/vmlinuz-$noyau" "$cible/boot/initrd.img-$noyau"

etape="réglages"
barre 91
dis "Derniers réglages"
mkdir -p $cible/boot/efi
mount "$esp" $cible/boot/efi
printf 'UUID=%s / ext4 errors=remount-ro 0 1\nUUID=%s /boot/efi vfat umask=0077 0 1\n' \
  "$(blkid -s UUID -o value "$racine")" "$(blkid -s UUID -o value "$esp")" > $cible/etc/fstab
if [ -n "$chiffre" ]; then
  printf 'UUID=%s /boot ext4 defaults 0 2\n' "$(blkid -s UUID -o value "$noyaux")" >> $cible/etc/fstab
  printf 'pixel-os UUID=%s none luks,discard,initramfs\n' "$(blkid -s UUID -o value "$coffre")" > $cible/etc/crypttab
fi
# L'image est fabriquée sur un autre PC : la batterie se vérifie ici.
energie=$cible/etc/xdg/pixel-os/lxqt/lxqt-powermanagement.conf
sed -i '/^enableBatteryWatcher=/d' "$energie"
ls /sys/class/power_supply/BAT* >/dev/null 2>&1 || echo 'enableBatteryWatcher=false' >> "$energie"

etape="programme de démarrage"
barre 94
for d in dev proc sys; do mount --rbind /$d $cible/$d; done
[ "$mode" = garde ] || chroot $cible grub-install --target=i386-pc "$disque"
# Chemin de secours : certains PC ignorent l'entrée normale.
chroot $cible grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=debian --no-nvram --removable
if [ -d /sys/firmware/efi ]; then
  chroot $cible grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=debian
fi
# Windows sur ce PC : un menu au démarrage pour choisir, et la même heure pour les deux.
mkdir -p /run/autre
for p in $(lsblk -nrpo NAME,PARTTYPE | awk 'tolower($2)=="c12a7328-f81f-11d2-ba4b-00a0c93ec93b" {print $1}'); do
  if [ "$p" = "$esp" ] || ! mount -o ro "$p" /run/autre 2>/dev/null; then continue; fi
  if [ -e /run/autre/EFI/Microsoft/Boot/bootmgfw.efi ]; then
    cat > $cible/etc/grub.d/11_windows <<FIN
#!/bin/sh
cat <<'MENU'
menuentry 'Windows' --class windows {
  insmod part_gpt
  insmod fat
  search --no-floppy --fs-uuid --set=root $(blkid -s UUID -o value "$p")
  chainloader /EFI/Microsoft/Boot/bootmgfw.efi
}
MENU
FIN
    # Les entrées de Debian, à notre nom. GRUB_DISTRIBUTOR ne convient pas : il change aussi le dossier de démarrage.
    cat > $cible/etc/grub.d/10_pixel_os <<'FIN'
#!/bin/sh
sh /etc/grub.d/10_linux | sed 's/Advanced options for Debian GNU\/Linux/Options avancées/; s/Debian GNU\/Linux/Pixel OS/g'
FIN
    chmod 755 $cible/etc/grub.d/11_windows $cible/etc/grub.d/10_pixel_os
    chmod a-x $cible/etc/grub.d/10_linux $cible/etc/grub.d/30_uefi-firmware
    mkdir -p $cible/boot/grub/pixel-os
    cp /run/live/medium/live/choix.png /run/live/medium/live/choix.txt $cible/boot/grub/pixel-os/
    printf 'GRUB_TIMEOUT_STYLE=menu\nGRUB_TIMEOUT=10\nGRUB_GFXMODE=1280x800,auto\nGRUB_THEME=/boot/grub/pixel-os/choix.txt\n' \
      > $cible/etc/default/grub.d/pixel-os-menu.cfg
    printf '0.0 0 0.0\n0\nLOCAL\n' > $cible/etc/adjtime
  fi
  umount /run/autre
done
barre 97
# Le démarrage de ce PC, sans les pilotes graphiques des autres. En cas d'échec, celui de la clé reste ; il ne saurait pas ouvrir un disque chiffré.
chroot $cible env PIXEL_OS_PC=1 update-initramfs -u || { [ -z "$chiffre" ] && cp /run/live/medium/live/initrd "$cible/boot/initrd.img-$noyau"; }
chroot $cible update-grub
# Tous les autres systèmes (Ubuntu, Fedora, un second Windows…) au menu. Les images d'avant la 0.9.7 n'ont pas ce programme.
[ ! -x $cible/usr/local/sbin/pixel-os-demarrage ] || chroot $cible /usr/local/sbin/pixel-os-demarrage || true
sync
# À 100 %, Pix demande de retirer la clé : sans clé, on s'arrête juste avant.
if [ -n "$duo" ]; then barre 99; dis "C'est prêt ! L'ordinateur redémarre tout seul."; else barre 100; dis " "; fi
sleep 15
# Pas de clé à retirer : on redémarre directement sur le choix entre Pixel OS et Windows.
if [ -n "$duo" ]; then systemctl reboot; else systemctl poweroff; fi
'@ + "`n"

# Le script des images qui ne savent pas encore démarrer sans clé, par sa somme. Seul celui-là est remplacé :
# un script inconnu pourrait proposer d'effacer un disque, donc Pixel Duo s'arrête avant de toucher au disque.
$PixelOldInstallers = @('5f5e674a1171f3547402621badaea58342bc220a137f231bdfc05ef73b145835')

function Get-PixelInstallerKind([string]$Root) {
    $path = Join-Path $Root 'live/installe'
    if (-not (Test-Path -LiteralPath $path)) { return 'absent' }
    if ([IO.File]::ReadAllText($path).Contains('duo=oui')) { return 'duo' }
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -in $PixelOldInstallers) { return 'ancien' }
    'inconnu'
}

function Assert-PixelInstaller($Distro, [string]$Root) {
    if ($Distro.Id -ne 'pixel-os') { return }
    if ((Get-PixelInstallerKind $Root) -notin 'duo', 'ancien') {
        throw "Cette version de Pixel OS n'est pas encore prise en charge sans clé USB. Rien n'a été modifié. Prenez la dernière version de Pixel Duo, ou installez avec une clé."
    }
}

# Fins de ligne Unix et pas de marque d'ordre des octets : sinon Linux ne lancerait pas le script.
function Repair-PixelInstaller($Distro, [string]$Root) {
    if ($Distro.Id -ne 'pixel-os' -or (Get-PixelInstallerKind $Root) -eq 'duo') { return }
    Assert-PixelInstaller $Distro $Root
    $file = Get-Item -LiteralPath (Join-Path $Root 'live/installe') -Force
    $file.IsReadOnly = $false
    [IO.File]::WriteAllText($file.FullName, ($PixelInstaller -replace "`r", ''), (New-Object Text.UTF8Encoding($false)))
    if ((Get-PixelInstallerKind $Root) -ne 'duo') { throw "Le script d'installation de Pixel OS n'a pas pu être préparé." }
    Write-Log "Script d'installation de Pixel OS préparé pour démarrer sans clé."
}

# Sans noms Joliet, Windows lit l'image avec ses noms ISO 9660 : majuscules, et _DISK pour .disk. GRUB cherche
# /.disk/info et s'arrête sinon sur « grub> » ; le système vivant cherche *.squashfs en minuscules. Les images jusqu'à la
# 0.9.5 sont dans ce cas. Les vrais noms sont donc remis sur la partition. Recommencer ne change rien.
$PixelRealNames = @{ '_disk' = '.disk'; 'x86_64_efi' = 'x86_64-efi'; 'pixel_os.txt' = 'pixel-os.txt' }
$PixelNeededFiles = @('.disk/info', 'boot/grub/grub.cfg', 'boot/grub/pixel-os.txt', 'live/vmlinuz', 'live/initrd', 'live/installe', 'live/filesystem.squashfs')

function Repair-PixelNames($Distro, [string]$Root) {
    if ($Distro.Id -ne 'pixel-os') { return }
    foreach ($top in @(Get-ChildItem -LiteralPath $Root -Force | Where-Object { $_.Name -match '^(_disk|\.disk|boot|live|isolinux)$' })) {
        # Du plus profond au moins profond, pour que les chemins restent bons.
        $items = @($top) + @(if ($top.PSIsContainer) { Get-ChildItem -LiteralPath $top.FullName -Recurse -Force })
        foreach ($item in @($items | Sort-Object { $_.FullName.Length } -Descending)) {
            $name = $item.Name.ToLowerInvariant().TrimEnd('.')
            if ($PixelRealNames.ContainsKey($name)) { $name = $PixelRealNames[$name] }
            if ($name -ceq $item.Name) { continue }
            # En deux fois : FAT32 ne voit pas de différence entre deux noms qui ne changent que de casse.
            $parent = Split-Path $item.FullName -Parent
            $between = Join-Path $parent "pixel-duo-$([guid]::NewGuid().ToString('N')).tmp"
            if ($item.PSIsContainer) { [IO.Directory]::Move($item.FullName, $between); [IO.Directory]::Move($between, (Join-Path $parent $name)) }
            else { [IO.File]::Move($item.FullName, $between); [IO.File]::Move($between, (Join-Path $parent $name)) }
        }
    }
    foreach ($needed in $PixelNeededFiles) {
        $folder = $Root
        foreach ($part in $needed.Split('/')) {
            $found = @([IO.Directory]::GetFileSystemEntries($folder) | Where-Object { [IO.Path]::GetFileName($_) -ceq $part })
            if (-not $found.Count) { throw "L'installateur est incomplet : il manque $needed. Annulez tout et recommencez." }
            $folder = $found[0]
        }
    }
}
