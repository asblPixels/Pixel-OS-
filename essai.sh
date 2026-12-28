#!/bin/sh
# Pose la version d'essai de Pixel OS, avec des fenêtres. Lancé par Essai-Pixel-OS.desktop.
main() {
  t="Version d'essai de Pixel OS"
  export GSK_RENDERER=cairo
  zenity --question --title="$t" --width=460 --ok-label="Installer" --cancel-label="Plus tard" --text="Cette version d'essai change le bureau et les menus. Vos fichiers ne changent pas.

À réserver à un ordinateur de test. Votre mot de passe sera demandé." 2>/dev/null || exit 0
  d=$(mktemp -d); trap 'rm -rf "$d"' EXIT; chmod 755 "$d"
  site=https://raw.githubusercontent.com/asblPixels/Pixel-OS-/essai-mise-a-jour
  if curl -fsSL --retry 3 -o "$d/m.deb" "$site/Pixel-OS-mise-a-jour.deb" && pkexec dpkg -i "$d/m.deb" > "${XDG_CACHE_HOME:-$HOME/.cache}/pixel-os-essai.log" 2>&1; then
    zenity --info --title="$t" --width=460 --text="C'est prêt. Redémarrez pour voir le nouveau bureau." 2>/dev/null
  else
    zenity --error --title="$t" --width=460 --text="L'installation n'a pas abouti. Vérifiez Internet et le mot de passe, puis recommencez." 2>/dev/null
  fi
}
main
