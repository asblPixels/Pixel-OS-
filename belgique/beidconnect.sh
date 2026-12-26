#!/bin/sh
# Refait beidconnect.deb, le module de signature eID de l'État (BOSA), depuis son code officiel.
# L'État ne publie pas encore ce paquet pour Debian. À lancer sur Debian 13, avec sudo.
set -eu
commit=f548e795b61667a663d66a2cc4c23b9fe3de9551 # version 2.12
ici=$(cd "$(dirname "$0")" && pwd)
apt-get install -y --no-install-recommends git build-essential debhelper pkg-config libboost-dev libpcsclite-dev python3
d=$(mktemp -d)
git clone https://github.com/Fedict/fts-beidconnect "$d/source"
cd "$d/source"
git checkout -q "$commit"
# « ~ » : le jour où l'État publie son paquet 2.12, le sien passe devant.
sed -i '1s/(.*)/(2.12~pixelos1)/' debian/changelog
DEB_BUILD_OPTIONS=noautodbgsym dpkg-buildpackage -b -us -uc
cp "$d"/beidconnect_*_amd64.deb "$ici/beidconnect.deb"
