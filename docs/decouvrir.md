[Documentation de Pixel OS](../README.md) › **Visite en images**

# Visite en images

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Le bureau](#le-bureau)
- [Les applications](#les-applications)
- [Plume, intégré d'origine](#plume-intégré-dorigine)
- [Sept apparences](#sept-apparences)
- [Clair ou sombre](#clair-ou-sombre)
- [Quatre-vingt-dix-sept fonds d'écran](#quatre-vingt-dix-sept-fonds-décran)
- [Et le reste](#et-le-reste)
- [Ce que Pixel OS ajoute à Debian](#ce-que-pixel-os-ajoute-à-debian)

Voici à quoi ressemble Pixel OS et ce qu'il contient. Tout ce que vous voyez ici est prêt dès le premier démarrage.

## Le bureau

Une barre fine en haut, vos applications en bas, et rien d'autre. La pastille aux deux yeux, en haut à gauche, c'est Pix : il ouvre vos applications.

<img src="bureau.png" width="800" alt="Le bureau de Pixel OS : l'accueil en tuiles, Pix qui salue, une barre fine en haut avec Applications et l'heure, et un dock arrondi en bas">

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

## Sept apparences

Pixel OS, façon Windows 10, façon Windows 11, façon Mac, et les trois de Pixstyle, en verre dépoli : Givre, Obsidienne et Prisme. Le changement est immédiat, sans redémarrer.

<img src="pixstyle.jpg" width="100%" alt="Trois bureaux côte à côte. Givre : clair, un bonjour au centre et un dock en bas. Obsidienne : sombre, une grande horloge et un dock à gauche. Prisme : clair, une seule barre en bas, avec Pix à gauche.">

Chaque apparence a ses icônes : celles de Pix, façon Windows ou façon Mac. Vous pouvez aussi les mélanger, dans les Réglages. Sur un PC modeste, le flou laisse la place à un fond uni, plus rapide.

<table>
<tr><td><img src="bureau.png" alt="Façon Pixel OS : accueil en tuiles, barre en haut et dock en bas"></td><td><img src="windows.png" alt="Façon Windows 10 : barre des tâches en bas, menu ouvert à gauche"></td><td><img src="windows11.png" alt="Façon Windows 11 : barre de verre détachée du bord, Pix à gauche, applications au milieu"></td><td><img src="mac.png" alt="Façon Mac : barre claire en haut, dock clair et boutons ronds à gauche de la fenêtre"></td></tr>
<tr><td align="center"><b>Pixel OS</b></td><td align="center"><b>Façon Windows 10</b></td><td align="center"><b>Façon Windows 11</b></td><td align="center"><b>Façon Mac</b></td></tr>
</table>

## Clair ou sombre

Un clic sur « Clair ou sombre », dans les applications, et tout le bureau change : barre, menus, fenêtres, LibreOffice, Brave et courriel. Le choix est gardé d'une fois à l'autre.

<table>
<tr><td width="50%"><img src="fichiers.png" alt="Fenêtre Fichiers en thème clair, avec les dossiers Documents, Images, Musique, Téléchargements et Vidéos"></td><td width="50%"><img src="sombre.png" alt="L'accueil en thème sombre, sur un coucher de soleil derrière un terril"></td></tr>
<tr><td align="center"><b>Clair</b></td><td align="center"><b>Sombre</b></td></tr>
</table>

Une application déjà ouverte peut demander d'être fermée puis rouverte pour changer tout à fait.

## Quatre-vingt-dix-sept fonds d'écran

Rangés par famille : les sobres pour le travail, Boussu, Pix en action, le logo Pixel OS, le cyberpunk, Pixelle, la Belgique (dont Manneken-Pix), Pix et Pixelle ensemble, et des paysages plus sobres.

<img src="fonds.jpg" width="800" alt="Un aperçu des fonds d'écran, rangés par famille">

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
| Apparence | Selon le bureau choisi | Sept au choix, en clair ou en sombre, et quatre-vingt-dix-sept fonds d'écran |
| Mises à jour | À régler | Automatiques, sans redémarrage imposé |
| Mémoire pleine | Le PC peut se figer | Mémoire compressée pour l'éviter |
| Besoin d'aide | Forums | Les coordonnées de Pixel's dans les applications |

**Ce n'est pas le bon choix** si vous dépendez d'un logiciel réservé à Windows, comme Photoshop ou certains jeux.

---

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/decouvrir.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
