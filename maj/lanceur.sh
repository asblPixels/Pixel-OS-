#!/bin/sh
# Met à jour un Pixel OS 0.9.5 ou plus ancien avec des fenêtres, sans Terminal.
# Lancé par Mettre-a-jour-Pixel-OS.desktop, que l'on télécharge et que l'on ouvre. Ensuite, tout se fait seul.
set -u
main() { # dans une fonction : un téléchargement coupé en route ne lance rien
  titre="Mise à jour de Pixel OS"
  export GSK_RENDERER=cairo # comme pixel-os-logiciels
  zenity --question --title="$titre" --width=460 --ok-label="Mettre à jour" --cancel-label="Plus tard" \
    --text="Pixel OS va recevoir ses nouveautés, dont les favoris belges et la carte d'identité.

Vos fichiers ne changent pas. Fermez Internet (Brave), puis cliquez sur « Mettre à jour ». Votre mot de passe est demandé une dernière fois : au départ, c'est « pixel »." 2>/dev/null || exit 0
  d=$(mktemp -d)
  trap 'rm -rf "$d"' EXIT
  if ! curl -fsSL --retry 3 -o "$d/maj.sh" https://raw.githubusercontent.com/asblPixels/Pixel-OS-/main/mise-a-jour.sh; then
    zenity --error --title="$titre" --width=460 --text="Internet ne répond pas. Vérifiez la connexion, puis recommencez." 2>/dev/null
    exit 1
  fi
  # La fenêtre d'attente s'ouvre à la première ligne, donc après le mot de passe : avant, elle lui prendrait le clavier.
  { pkexec sh "$d/maj.sh" 2>&1; echo $? > "$d/code"; } | tee "${XDG_CACHE_HOME:-$HOME/.cache}/pixel-os-maj.log" |
    if IFS= read -r _; then
      { sed -un 's/^== \(.*\) ==$/# \1/p'; } |
        zenity --progress --pulsate --auto-close --no-cancel --width=460 --title="$titre" --text="Je m'en occupe…" 2>/dev/null
      cat >/dev/null
    fi
  case $(cat "$d/code") in
    0) zenity --info --title="$titre" --width=460 --text="C'est fait ! Rouvrez Internet : les favoris sont sous la barre d'adresse.

Redémarrez quand vous voulez pour voir les autres nouveautés. Les prochaines arriveront toutes seules." 2>/dev/null ;;
    126) ;; # mot de passe annulé
    *) zenity --error --title="$titre" --width=460 --text="La mise à jour n'a pas abouti. Vérifiez qu'Internet fonctionne et que Brave est fermé, puis recommencez.

Aide Pixel's : +32 456 96 03 28" 2>/dev/null ;;
  esac
}
main
