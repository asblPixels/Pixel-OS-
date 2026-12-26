<div align="center">

# Pixel OS

**La simplicité pour tous, sans rien sacrifier.**

<img src="docs/demarrage.gif" width="600" alt="Écran de démarrage de Pixel OS : le robot Pix lève le bras et salue, avec le texte « Bonjour ! Votre ordinateur démarre »">

Un ordinateur en français, prêt à l'emploi, par l'[ASBL Pixel's](https://www.asblpixels.be) à Boussu.

</div>

> [!WARNING]
> **En construction.** Pixel OS n'a pas encore été essayé sur un vrai PC. Ne l'installez pas sur un ordinateur qui contient des données importantes.

## Pourquoi Pixel OS existe

Beaucoup d'ordinateurs fonctionnent encore très bien, mais Windows 11 les refuse. Chez Pixel's, nous préférons les réparer et leur donner une seconde vie.

Reste une difficulté : un système léger demande souvent des réglages, et celui qui reçoit le PC n'a pas à les connaître. Pixel OS fait ce travail une fois, pour tout le monde.

## Notre philosophie

La même que celle de l'ASBL : **la simplicité pour tous, mais pas au détriment du reste.**

- **Simple.** Les tâches de tous les jours doivent tenir en trois clics maximum.
- **Pas bridé.** Les outils avancés restent là. Ils sont rangés, pas supprimés.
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
| Mises à jour | À régler | Automatiques, sans redémarrage imposé |
| Mémoire pleine | Le PC peut se figer | Mémoire compressée pour l'éviter |
| Besoin d'aide | Forums | Les coordonnées de Pixel's dans les applications |

**Ce n'est pas le bon choix** si vous dépendez d'un logiciel réservé à Windows, comme Photoshop ou certains jeux.

## En images

**Au démarrage**, Pix vous salue (en haut de cette page). À l'extinction, il vous dit « À bientôt ! ».

**L'écran de connexion** n'apparaît que si vous fermez votre session. Au démarrage, le bureau s'ouvre tout seul.

<img src="docs/connexion.png" width="600" alt="Écran de connexion : l'heure, le mot Bonjour, un champ pour le nom, un champ pour le mot de passe, le bouton Entrer et Pix">

**Le bureau** : une barre fine en haut, vos applications en bas, et rien d'autre.

<img src="docs/bureau.png" width="600" alt="Bureau bleu et sarcelle avec Pix qui salue, une barre fine en haut avec Activités, la date et l'heure, et un dock arrondi en bas">

**Les applications** : la touche Windows les montre toutes, avec des noms simples. Un clic suffit.

<img src="docs/menu.png" width="600" alt="Grille des applications en plein écran sur le fond d'écran flouté, avec une recherche en haut">

**Trois apparences**, à changer d'un clic dans Réglages, Apparence : Pixel OS (façon GNOME), façon Windows 10 et façon Mac. Vos habitudes restent, Pix aussi.

<img src="docs/apparences.jpg" width="600" alt="Les trois apparences côte à côte : barre en haut et dock sombre, barre des tâches façon Windows 10, barre claire et dock façon Mac">

**Quinze fonds d'écran avec Pix** : l'espace, la plage, un terril du Borinage, l'atelier, Noël… Dans Réglages, Fonds d'écran.

<img src="docs/fonds.jpg" width="600" alt="Galerie des quinze fonds d'écran mettant en scène Pix">

**Vos fichiers** : les dossiers habituels, toujours à gauche.

<img src="docs/fichiers.png" width="600" alt="Fenêtre Fichiers avec les dossiers Bureau, Documents, Images, Musique, Téléchargements et Vidéos">

**Le tableur** : LibreOffice, avec les mêmes fenêtres que le reste.

<img src="docs/tableur.png" width="600" alt="Tableur LibreOffice ouvert sur un petit budget, dans une fenêtre claire">

**À propos de Pixel OS** : l'aide et les mentions légales au même endroit.

<img src="docs/a-propos.png" width="600" alt="Page À propos de Pixel OS avec le téléphone, WhatsApp, l'e-mail, le site et les mentions légales de l'ASBL Pixel's">

## Où en est le projet

| Partie | Dossier | État |
|---|---|---|
| Démarrage avec Pix | `plymouth/` | Testé sur écran virtuel |
| VLC, pilotes, mises à jour, mémoire | `systeme/` | Installation testée sur Debian 13, matériel réel à vérifier |
| Aide et mentions légales | `infos/` | Page prête |
| Plume d'office | `plume/` | Installation et ouverture de documents testées sur Debian 13 |
| Bureau aux couleurs de Pixel's | `bureau/` | Testé sur PC virtuels, matériel réel à vérifier |
| Clé USB qui installe tout | `cle-usb/` | Installation et premier démarrage testés sur PC virtuels (BIOS et UEFI) |

## Installer

Réservez Pixel OS à un ordinateur d'essai pour l'instant : il n'a pas encore été testé sur un vrai PC.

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

## Aide et contact

**ASBL Pixel's**, Rue Alfred Dendal (B) 56, 7300 Boussu, Belgique<br>
Numéro d'entreprise : BE 1013.334.947<br>
[+32 456 96 03 28](tel:+32456960328) · [infos@asblpixels.be](mailto:infos@asblpixels.be) · [www.asblpixels.be](https://www.asblpixels.be)

Prenez rendez-vous avant d'apporter un appareil.

## Licence

Le code de Pixel OS est sous [GNU GPL version 3](LICENSE). Chaque logiciel installé garde sa propre licence. Les polices Sora, Manrope et Inter sont sous licence SIL Open Font 1.1.

Pixel OS repose sur Debian, mais n'est ni édité ni approuvé par le projet Debian. Debian est une marque de Software in the Public Interest, Inc.
