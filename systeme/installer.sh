#!/bin/sh
# Pixel OS : VLC et codecs, pilotes, mises à jour automatiques, réglages de performance.
# Retirer les réglages (les paquets restent) : sudo ./installer.sh --retirer
set -eu
[ "$(id -u)" = 0 ] || { echo "À lancer avec sudo." >&2; exit 1; }
export DEBIAN_FRONTEND=noninteractive

sources=/etc/apt/sources.list.d/pixel-os.sources
maj=/etc/apt/apt.conf.d/52pixel-os
zram=/etc/systemd/zram-generator.conf.d/pixel-os.conf
sysctl=/etc/sysctl.d/90-pixel-os.conf
journal=/etc/systemd/journald.conf.d/pixel-os.conf

if [ "${1:-}" = --retirer ]; then
  rm -f "$maj" "$zram" "$sysctl" "$journal"
  echo "Réglages retirés, effectif au prochain démarrage."
  exit 0
fi

# Les firmwares et pilotes des fabricants sont hors de la section « main » de Debian.
cat > "$sources" <<'FIN'
Types: deb
URIs: http://deb.debian.org/debian
Suites: trixie trixie-updates
Components: contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: http://security.debian.org/debian-security
Suites: trixie-security
Components: contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
FIN
apt-get update
apt-get full-upgrade -y

apt-get install -y \
  vlc vlc-l10n libavcodec-extra gstreamer1.0-libav gstreamer1.0-plugins-ugly \
  firmware-linux firmware-iwlwifi firmware-realtek firmware-atheros firmware-brcm80211 \
  firmware-mediatek firmware-sof-signed intel-microcode amd64-microcode \
  mesa-va-drivers mesa-vulkan-drivers i965-va-driver intel-media-va-driver \
  unattended-upgrades systemd-zram-generator nvidia-detect mokutil pciutils

# Pilote NVIDIA officiel : seulement si Debian le recommande pour CETTE carte.
# Sinon (ex. GTX 650, abandonnée par NVIDIA) le pilote libre nouveau reste en place.
if nvidia-detect 2>/dev/null | grep -qx ' *nvidia-driver'; then
  if mokutil --sb-state 2>/dev/null | grep -q enabled; then
    echo "NVIDIA : Secure Boot est actif, pilote libre conservé (le pilote officiel serait bloqué)." >&2
  else
    apt-get install -y linux-headers-amd64 nvidia-driver
  fi
fi

mkdir -p "${zram%/*}" "${journal%/*}"
# Mises à jour chaque jour, jamais de redémarrage imposé. Sans les descriptions anglaises : 28 % de données en moins.
# deb.debian.org envoie déjà vers le serveur le plus proche.
cat > "$maj" <<'FIN'
Acquire::Languages "fr";
Acquire::Retries "3";
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::AutocleanInterval "7";
Unattended-Upgrade::Origins-Pattern:: "site=brave-browser-apt-release.s3.brave.com";
Unattended-Upgrade::Automatic-Reboot "false";
Unattended-Upgrade::Remove-Unused-Kernel-Packages "true";
FIN
# Mémoire compressée : évite que le PC se fige quand la RAM est pleine.
printf '[zram0]\nzram-size = min(ram / 2, 4096)\ncompression-algorithm = zstd\n' > "$zram"
echo 'vm.swappiness = 100' > "$sysctl"
printf '[Journal]\nSystemMaxUse=200M\n' > "$journal"
systemctl enable fstrim.timer

# VLC sans questions au premier lancement ; ne touche pas à un réglage existant.
regle_vlc() { # dossier personnel, propriétaire
  [ -e "$1/.config/vlc/vlcrc" ] && return 0
  install -d -o "$2" -g "$2" "$1/.config" "$1/.config/vlc"
  printf '[qt]\nqt-privacy-ask=0\n[core]\nmetadata-network-access=0\n' > "$1/.config/vlc/vlcrc"
  chown "$2:$2" "$1/.config/vlc/vlcrc"
}
regle_vlc /etc/skel root
getent passwd | while IFS=: read -r nom _ uid _ _ maison _; do
  if [ "$uid" -ge 1000 ] && [ "$uid" -lt 60000 ] && [ -d "$maison" ]; then
    regle_vlc "$maison" "$(id -u "$nom")"
  fi
done
echo "Système prêt. Redémarrez pour tout activer."
