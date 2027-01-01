#!/bin/sh
# Demande à pixel-os-windows les images du premier compte trouvé, comme le ferait Pix (essais/pc.sh, cas windows).
{ sleep 15; echo '{"dossiers": [["0", "images"]], "favoris": []}'; sleep 15; } | pixel-os-windows > /var/tmp/essai-windows.txt 2>&1
