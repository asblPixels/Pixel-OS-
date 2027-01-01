#!/bin/sh
# Ouvre « Capturer l'écran » dans la session et dit ce qui est prêt sur une clé neuve (essais/pc.sh, cas vide-bios).
{
  echo "texte : $(tesseract --list-langs 2>&1 | tr '\n' ' ')"
  if python3 -I /usr/share/pixel-os/ecrans/capture.py; then echo "film : oui"; else echo "film : non ($?)"; fi
} > /var/tmp/essai-capture.txt 2>&1
pkill -f pixel-os-bienvenue
sleep 2
pixel-os-ecran capture >> /var/tmp/essai-capture.txt 2>&1
