<div align="center">

# Pixel OS

**La simplicité pour tous, sans rien sacrifier.**

<img src="docs/demarrage.gif" width="600" alt="Écran de démarrage de Pixel OS : le robot Pix lève le bras et salue, avec le texte « Bonjour ! Votre ordinateur démarre »">

Un ordinateur en français, prêt à l'emploi, par l'[ASBL Pixel's](https://www.asblpixels.be) à Boussu.

[En images](#en-images) · [Au quotidien](#au-quotidien) · [Installer](#installer) · [État du projet](#état-du-projet) · [Aide](#aide-et-contact)

</div>

> [!WARNING]
> **En construction.** Pixel OS n'a pas encore été essayé sur un vrai PC. Ne l'installez pas sur un ordinateur qui contient des données importantes.

## Pourquoi Pixel OS existe

Beaucoup d'ordinateurs fonctionnent encore très bien, mais Windows 11 les refuse. Chez Pixel's, nous préférons les réparer et leur donner une seconde vie.

Reste une difficulté : un système léger demande souvent des réglages, et celui qui reçoit le PC n'a pas à les connaître. Pixel OS fait ce travail une fois, pour tout le monde.

## Notre philosophie

La même que celle de l'ASBL : **la simplicité pour tous, mais pas au détriment du reste.**

- **Simple.** Les tâches de tous les jours doivent tenir en trois clics maximum.
- **Pas bridé.** Les outils avancés sont rangés, pas supprimés. Un réglage les fait revenir.
- **Familier.** Vous venez de Windows ou d'un Mac ? Le bureau peut prendre la même disposition.
- **Sûr.** Les corrections de sécurité s'installent seules, sans redémarrage imposé.
- **Respectueux.** Pas de compte à créer. Pixel OS n'envoie aucune donnée à l'ASBL.
- **Sans réinventer la roue.** Nous habillons et réglons des logiciels éprouvés, nous ne les refaisons pas.

## Pourquoi c'est mieux pour nos usagers

Pixel OS n'est pas meilleur que tout pour tout le monde. Il repose sur Debian, et voici ce qu'il y ajoute :

| | Debian 13 seule | Avec Pixel OS |
|---|---|---|
| Écrire, scanner, modifier un PDF | À choisir et à installer | [Plume](https://github.com/asblPixels/Plume) d'office |
| Tableur et présentations | Selon le bureau choisi | LibreOffice d'office |
| Internet | Firefox | Brave, qui bloque les publicités |
| Musique et vidéos | Selon le bureau choisi | VLC et les formats courants |
| Autres applications | Celles de Debian | Celles de Debian et de Flathub (Flatpak) |
| Pilotes des fabricants | En partie à ajouter soi-même | Ajoutés, selon la carte graphique |
| Apparence | Selon le bureau choisi | Trois au choix, et quinze fonds d'écran avec Pix |
| Mises à jour | À régler | Automatiques, sans redémarrage imposé |
| Mémoire pleine | Le PC peut se figer | Mémoire compressée pour l'éviter |
| Besoin d'aide | Forums | Les coordonnées de Pixel's dans les applications |

**Ce n'est pas le bon choix** si vous dépendez d'un logiciel réservé à Windows, comme Photoshop ou certains jeux.

## En images

### Le bureau

Une barre fine en haut, vos applications en bas, et rien d'autre.

<img src="docs/bureau.png" width="800" alt="Bureau bleu et sarcelle avec Pix qui salue, une barre fine en haut avec Activités, la date et l'heure, et un dock arrondi en bas">

### Les applications

La touche Windows les montre toutes, avec des noms simples. Un clic en ouvre une, une recherche se trouve en haut.

<img src="docs/menu.png" width="800" alt="Grille des applications en plein écran sur le fond d'écran flouté, avec une recherche en haut">

### Plume, intégré d'origine

[Plume](https://github.com/asblPixels/Plume) est le traitement de texte de l'ASBL Pixel's. Il est installé avec le système, comme une vraie application : rien à télécharger, pas de compte, et il fonctionne sans Internet.

<img src="docs/plume.png" width="800" alt="Une invitation au format Word ouverte dans Plume, avec son ruban d'outils, sur le bureau Pixel OS">

- **Un double-clic suffit.** Les documents Word, OpenDocument, RTF, texte et PDF s'ouvrent dans Plume.
- **Toujours à portée.** Il est dans la barre du bas et dans les applications, quelle que soit l'apparence choisie.
- **Quatre outils en un.** Écrire, dicter, scanner et modifier un PDF.

LibreOffice complète Plume pour les tableaux et les présentations.

### Trois apparences

Pixel OS (façon GNOME), façon Windows 10 ou façon Mac. Le changement est immédiat, sans redémarrer.

<table>
<tr><td><img src="docs/bureau.png" alt="Façon GNOME : barre sombre en haut et dock en bas"></td><td><img src="docs/windows.png" alt="Façon Windows 10 : barre des tâches en bas, menu ouvert à gauche"></td><td><img src="docs/mac.png" alt="Façon Mac : barre claire en haut, dock clair et boutons ronds à gauche de la fenêtre"></td></tr>
<tr><td align="center"><b>Pixel OS</b></td><td align="center"><b>Façon Windows 10</b></td><td align="center"><b>Façon Mac</b></td></tr>
</table>

### Quinze fonds d'écran avec Pix

L'espace, la plage, un terril du Borinage, l'atelier, Noël…

<img src="docs/fonds.jpg" width="800" alt="Galerie des quinze fonds d'écran mettant en scène Pix">

### Et le reste

<table>
<tr><td width="50%"><img src="docs/fichiers.png" alt="Fenêtre Fichiers avec les dossiers Documents, Images, Musique, Téléchargements et Vidéos"></td><td width="50%"><img src="docs/tableur.png" alt="Tableur LibreOffice ouvert sur un petit budget"></td></tr>
<tr><td align="center"><b>Fichiers</b> : les dossiers habituels, toujours à gauche</td><td align="center"><b>Tableur</b> : LibreOffice, prêt à servir</td></tr>
<tr><td><img src="docs/connexion.png" alt="Écran de connexion avec l'heure, un champ pour le nom, un champ pour le mot de passe et Pix"></td><td><img src="docs/a-propos.png" alt="Page d'aide avec le téléphone, l'e-mail, le site et les mentions légales de l'ASBL Pixel's"></td></tr>
<tr><td align="center"><b>Connexion</b> : seulement si vous fermez la session</td><td align="center"><b>Aide et contact</b> : nos coordonnées et les mentions légales</td></tr>
</table>

## Au quotidien

| Pour… | Faites |
|---|---|
| Écrire une lettre | Plume, dans la barre du bas |
| Lire ou modifier un PDF | Double-clic sur le fichier, puis « Modifier le PDF » |
| Voir toutes les applications | Touche Windows, ou « Activités » en haut à gauche |
| Changer l'apparence ou le fond d'écran | « Apparence » ou « Fonds d'écran », dans les applications |
| Se connecter au Wi-Fi | Icône réseau, près de l'heure |
| Ajouter une application | « Logithèque » |
| Faire une capture d'écran | Touche Impr. écran |
| Retrouver le terminal, le dessin ou les réglages techniques | Réglages, « Outils avancés » |
| Éteindre | Bouton en haut à droite (Pixel OS), logo en haut à gauche (Mac), menu Démarrer (Windows 10) |

Les mises à jour se font seules, chaque jour.

## Installer

**Il vous faut** un PC Intel ou AMD en 64 bits avec un disque interne d'au moins 15 Go. Nos essais utilisent 3 Go de mémoire.

### Avec une clé USB

> **L'installation efface tout le contenu de l'ordinateur.** Sauvegardez d'abord vos fichiers.

1. Sur un PC Debian ou Ubuntu avec 15 Go libres, dans le dossier de Pixel OS, fabriquez l'image :
   ```sh
   sudo apt install debootstrap squashfs-tools xorriso curl
   sudo ./cle-usb/fabriquer.sh
   ```
2. Écrivez `pixel-os.iso` sur une clé USB de 4 Go ou plus, par exemple avec [balenaEtcher](https://etcher.balena.io). La clé est effacée.
3. Démarrez l'ordinateur sur la clé et appuyez sur Enter.

<img src="docs/installation.png" width="800" alt="Trois temps de l'installation : Pix invite à appuyer sur Enter, la barre de progression avance, puis « C'est prêt ! Retirez la clé »">

C'est tout : ni question, ni compte, ni Internet. L'ordinateur s'éteint quand il est prêt. Retirez la clé et rallumez-le.

L'identifiant est `pixel` et le mot de passe `pixel`. **Changez ce mot de passe** : la marche à suivre est dans les applications, « Aide et contact ».

Chaque étape est détaillée dans [L'installation, étape par étape](docs/installation.md).

### Sur une Debian 13 déjà installée

Il faut une **Debian 13 en 64 bits** fraîchement installée, puis une seule commande, lancée depuis le dossier de Pixel OS :

```sh
sudo ./installer.sh
```

`sudo ./installer.sh --retirer` enlève l'habillage et les réglages. Les logiciels installés restent.

## État du projet

| | |
|---|---|
| ✅ Vérifié sur PC virtuels | Fabrication de la clé, installation et premier démarrage (BIOS et UEFI), bureau, trois apparences, applications d'office |
| ⏳ À vérifier sur de vrais PC | Wi-Fi, son, veille, batterie, luminosité, stabilité de Brave, dictée de Plume, imprimantes et scanners, pilote NVIDIA, Secure Boot |

| Dossier | Contenu |
|---|---|
| `cle-usb/` | La clé qui installe tout |
| `bureau/` | Bureau, apparences et fonds d'écran |
| `systeme/` | VLC, pilotes, mises à jour et mémoire |
| `plume/` | Plume, vérifié puis installé |
| `infos/` | Aide et mentions légales |
| `plymouth/` | Le démarrage avec Pix |

## Aide et contact

**ASBL Pixel's**, Rue Alfred Dendal (B) 56, 7300 Boussu, Belgique<br>
Numéro d'entreprise : BE 1013.334.947<br>
[+32 456 96 03 28](tel:+32456960328) · [infos@asblpixels.be](mailto:infos@asblpixels.be) · [www.asblpixels.be](https://www.asblpixels.be)

Prenez rendez-vous avant d'apporter un appareil.

## Licence

Le code de Pixel OS est sous [GNU GPL version 3](LICENSE). Chaque logiciel installé garde sa propre licence. Les polices Sora, Manrope et Inter sont sous licence SIL Open Font 1.1.

Pixel OS repose sur Debian, mais n'est ni édité ni approuvé par le projet Debian. Debian est une marque de Software in the Public Interest, Inc. GNOME, Windows et Mac appartiennent à leurs propriétaires : les apparences s'en inspirent, sans reprendre leurs logos ni leurs images.
