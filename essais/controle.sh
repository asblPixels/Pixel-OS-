#!/bin/sh
# Contrôles rapides, sans écran ni PC virtuel : essais/controle.sh. GitHub les lance à chaque envoi (controle.yml).
cd "$(dirname "$0")/.." || exit 1
rate=0
ko() { echo "KO : $1"; rate=1; }
lisible() { python3 -c 'import ast, sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' "$1"; }
liste=$(mktemp)
git ls-files > "$liste"
while IFS= read -r f; do
  [ -f "$f" ] || continue
  case $f in *.py) lisible "$f" || ko "$f"; continue ;; esac
  case $(head -c 40 "$f" | tr -d '\0' | head -n 1) in
    '#!'*python3*) lisible "$f" || ko "$f" ;;
    '#!'*bash*) bash -n "$f" || ko "$f" ;;
    '#!/bin/sh'*) sh -n "$f" || ko "$f" ;;
  esac
done < "$liste"
rm -f "$liste"
for essai in reglages infos liens windows; do python3 "essais/$essai.py" > /tmp/controle.$$ 2>&1 || { cat /tmp/controle.$$; ko "essais/$essai.py"; }; done
rm -f /tmp/controle.$$
grep -qxF "## Pixel OS $(cat version)" docs/versions.md || ko "docs/versions.md ne parle pas de la version $(cat version)"
[ $rate = 0 ] && echo "Tout est bon."
exit $rate
