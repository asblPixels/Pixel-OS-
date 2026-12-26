[Documentation de Pixel OS](../README.md) › **Découvrir le bureau**

# Découvrir le bureau

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Le bureau](#le-bureau)
- [Les applications](#les-applications)
- [Plume, intégré d'origine](#plume-intégré-dorigine)
- [Trois apparences](#trois-apparences)
- [Clair ou sombre](#clair-ou-sombre)
- [Vingt et un fonds d'écran](#vingt-et-un-fonds-décran)
- [Et le reste](#et-le-reste)
- [Ce que Pixel OS ajoute à Debian](#ce-que-pixel-os-ajoute-à-debian)

Avant d'installer, voici à quoi ressemble Pixel OS et ce qu'il contient. Tout ce que vous voyez ici est prêt dès le premier démarrage.

## Le bureau

Une barre fine en haut, vos applications en bas, et rien d'autre.

<img src="bureau.png" width="800" alt="Bureau bleu et sarcelle avec Pix qui salue, une barre fine en haut avec Activités, la date et l'heure, et un dock arrondi en bas">

## Les applications

La touche Windows les montre toutes, avec des noms simples. Un clic en ouvre une, une recherche se trouve en haut.

<img src="menu.png" width="800" alt="Grille des applications en plein écran sur le fond d'écran flouté, avec une recherche en haut">

## Plume, intégré d'origine

[Plume](https://github.com/asblPixels/Plume) est le traitement de texte de l'ASBL Pixel's. Il est installé avec le système, comme une vraie application : rien à télécharger, pas de compte, et il fonctionne sans Internet.

<img src="plume.png" width="800" alt="Une invitation au format Word ouverte dans Plume, avec son ruban d'outils, sur le bureau Pixel OS">

- **Un double-clic suffit.** Les documents Word, OpenDocument, RTF, texte et PDF s'ouvrent dans Plume.
- **Toujours à portée.** Il est dans la barre du bas et dans les applications, quelle que soit l'apparence choisie.
- **Quatre outils en un.** Écrire, dicter, scanner et modifier un PDF.

LibreOffice complète Plume pour les tableaux et les présentations. Au premier lancement, Plume prend le thème clair ou sombre du bureau. Le détail est dans le [guide technique](technique.md#plume).

## Trois apparences

Pixel OS (façon GNOME), façon Windows 10 ou façon Mac. Le changement est immédiat, sans redémarrer.

<table>
<tr><td><img src="bureau.png" alt="Façon GNOME : barre sombre en haut et dock en bas"></td><td><img src="windows.png" alt="Façon Windows 10 : barre des tâches en bas, menu ouvert à gauche"></td><td><img src="mac.png" alt="Façon Mac : barre claire en haut, dock clair et boutons ronds à gauche de la fenêtre"></td></tr>
<tr><td align="center"><b>Pixel OS</b></td><td align="center"><b>Façon Windows 10</b></td><td align="center"><b>Façon Mac</b></td></tr>
</table>

## Clair ou sombre

Un clic sur « Clair ou sombre », dans les applications, et tout le bureau change : barre, menus, fenêtres, LibreOffice, Brave et courriel. Le choix est gardé d'une fois à l'autre.

<table>
<tr><td width="50%"><img src="fichiers.png" alt="Fenêtre Fichiers en thème clair, avec les dossiers Documents, Images, Musique, Téléchargements et Vidéos"></td><td width="50%"><img src="sombre.png" alt="La même fenêtre en thème sombre, sur un fond d'écran de nuit"></td></tr>
<tr><td align="center"><b>Clair</b></td><td align="center"><b>Sombre</b></td></tr>
</table>

Une application déjà ouverte peut demander d'être fermée puis rouverte pour changer tout à fait.

## Vingt et un fonds d'écran

Quinze avec Pix : l'espace, la plage, un terril du Borinage, l'atelier, Noël… Et six plus sobres, qui ont chacun leur version de jour et de nuit : Pixels, Collines, Terrils, Vagues, Aurore et Uni.

<img src="fonds.jpg" width="800" alt="Galerie des vingt et un fonds d'écran">

## Et le reste

<table>
<tr><td width="33%"><img src="tableur.png" alt="Tableur LibreOffice ouvert sur un petit budget"></td><td width="33%"><img src="connexion.png" alt="Écran de connexion avec l'heure, un champ pour le nom, un champ pour le mot de passe et Pix"></td><td width="33%"><img src="a-propos.png" alt="Page d'aide avec le téléphone, l'e-mail, le site et les mentions légales de l'ASBL Pixel's"></td></tr>
<tr><td align="center"><b>Tableur</b> : LibreOffice, prêt à servir</td><td align="center"><b>Connexion</b> : seulement si vous fermez la session</td><td align="center"><b>Aide et contact</b> : nos coordonnées et les mentions légales</td></tr>
</table>

## Ce que Pixel OS ajoute à Debian

Pixel OS n'est pas meilleur que tout pour tout le monde. Il repose sur Debian, et voici ce qu'il y ajoute :

| | Debian 13 seule | Avec Pixel OS |
|---|---|---|
| Écrire, scanner, modifier un PDF | À choisir et à installer | [Plume](https://github.com/asblPixels/Plume) d'office |
| Tableur et présentations | Selon le bureau choisi | LibreOffice d'office |
| Internet | Firefox | Brave, qui bloque les publicités |
| Musique et vidéos | Selon le bureau choisi | VLC et les formats courants |
| Autres applications | Celles de Debian | Celles de Debian et de Flathub (Flatpak) |
| Pilotes des fabricants | En partie à ajouter soi-même | Ajoutés, selon la carte graphique |
| Apparence | Selon le bureau choisi | Trois au choix, en clair ou en sombre, et vingt et un fonds d'écran |
| Mises à jour | À régler | Automatiques, sans redémarrage imposé |
| Mémoire pleine | Le PC peut se figer | Mémoire compressée pour l'éviter |
| Besoin d'aide | Forums | Les coordonnées de Pixel's dans les applications |

**Ce n'est pas le bon choix** si vous dépendez d'un logiciel réservé à Windows, comme Photoshop ou certains jeux.

---

**← [Introduction](../README.md)  |  [Installer Pixel OS](installation.md) →**

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/decouvrir.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
