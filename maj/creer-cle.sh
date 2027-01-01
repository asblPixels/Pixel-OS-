#!/bin/sh
# Crée, une seule fois, la clé qui signe les mises à jour de Pixel OS. À lancer sur un ordinateur de l'ASBL, jamais en ligne.
#   sh maj/creer-cle.sh        la clé secrète va dans ~/Pixel-OS-cle-secrete, la clé publique dans maj/cle-publique.pem
# Perdue, plus aucun PC n'accepte de mise à jour : il faut alors passer par le fichier Pixel-OS-mise-a-jour.deb.
set -eu
secret=$HOME/Pixel-OS-cle-secrete
publique=$(cd "$(dirname "$0")" && pwd)/cle-publique.pem
[ ! -e "$secret/signature.pem" ] && [ ! -e "$publique" ] || { echo "Une clé existe déjà. Rien n'a changé." >&2; exit 1; }
umask 077
mkdir -p "$secret"
openssl genpkey -algorithm ed25519 -out "$secret/signature.pem"
openssl pkey -in "$secret/signature.pem" -pubout -out "$publique"
chmod 644 "$publique"
cat <<FIN
Clé créée. Il reste trois gestes :
1. Copiez le dossier $secret sur deux clés USB, rangées à deux endroits.
2. Sur GitHub : Settings, Secrets and variables, Actions, New repository secret. Nom : SIGNATURE_MAJ. Valeur : tout le texte de signature.pem.
3. Ajoutez maj/cle-publique.pem au dépôt. Ne mettez jamais signature.pem dans le dépôt.
FIN
