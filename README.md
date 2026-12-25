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
| Musique et vidéos | Selon le bureau choisi | VLC et les formats courants |
| Pilotes des fabricants | En partie à ajouter soi-même | Ajoutés, selon la carte graphique |
| Mises à jour | À régler | Automatiques |
| Mémoire pleine | Le PC peut se figer | Mémoire compressée pour l'éviter |
| Besoin d'aide | Forums | Les coordonnées de Pixel's dans le menu |

**Ce n'est pas le bon choix** si vous dépendez d'un logiciel réservé à Windows, comme Photoshop ou certains jeux.

## En images

**Au démarrage**, Pix vous salue (en haut de cette page). À l'extinction, il vous dit « À bientôt ! ».

**L'écran de connexion** suit, sur le même fond noir.

<img src="docs/connexion.png" width="600" alt="Écran de connexion : l'heure, le mot Bonjour, un champ pour le nom, un champ pour le mot de passe et le bouton Entrer">

**Le bureau** : une barre avec les tâches de tous les jours, et rien d'autre.

<img src="docs/bureau.png" width="600" alt="Bureau noir avec le carré turquoise de Pixel's et une barre en bas : Menu, Fichiers, Internet, Courriel, Plume, Photos, Musique, Vidéos, Logithèque et Réglages">

**Le menu** : des noms simples, en français.

<img src="docs/menu.png" width="600" alt="Menu ouvert avec les favoris : Fichiers, Internet, Courriel, Plume, Photos, Musique, Vidéos, Calculatrice, Imprimantes, Logithèque, Aide et à propos">

**Vos fichiers** : les dossiers habituels, toujours à gauche.

<img src="docs/fichiers.png" width="600" alt="Fenêtre Fichiers avec les dossiers Bureau, Documents, Images, Musique, Téléchargements et Vidéos">

**À propos de Pixel OS** : l'aide et les mentions légales au même endroit.

<img src="docs/a-propos.png" width="600" alt="Page À propos de Pixel OS avec le téléphone, WhatsApp, l'e-mail, le site et les mentions légales de l'ASBL Pixel's">

## Où en est le projet

| Partie | Dossier | État |
|---|---|---|
| Démarrage avec Pix | `plymouth/` | Testé sur écran virtuel |
| VLC, pilotes, mises à jour, mémoire | `systeme/` | Installation testée sur Debian 13, matériel réel à vérifier |
| Aide et mentions légales | `infos/` | Page prête |
| Plume d'office | `plume/` | Installation et ouverture de documents testées sur Debian 13 |
| Bureau aux couleurs de Pixel's | `bureau/` | Testé sur écran virtuel, matériel réel à vérifier |
| Clé USB qui installe tout | `cle-usb/` | En test sur PC virtuel |

Le code se construit dans la branche [`claude/boot-pix`](https://github.com/asblPixels/Pixel-OS-/tree/claude/boot-pix).

## Installer

Réservez Pixel OS à un ordinateur d'essai pour l'instant : il n'a pas encore été testé sur un vrai PC.

### Avec une clé USB

> **L'installation efface tout le disque choisi.** Sauvegardez d'abord vos fichiers.

1. Sur un PC Debian ou Ubuntu, dans le dossier de Pixel OS, fabriquez l'image :
   ```sh
   sudo apt install xorriso cpio curl
   ./cle-usb/fabriquer.sh
   ```
2. Écrivez `pixel-os.iso` sur une clé USB de 2 Go ou plus, par exemple avec [balenaEtcher](https://etcher.balena.io). La clé est effacée.
3. Démarrez l'ordinateur sur la clé et appuyez sur Enter.

L'installateur demande le Wi-Fi s'il n'y a pas de câble réseau, votre nom, un mot de passe, le disque s'il y en a plusieurs, puis la confirmation avant d'effacer. Le reste se fait seul. Internet est nécessaire pendant toute l'installation.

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

Le code de Pixel OS est sous [GNU GPL version 3](LICENSE). Chaque logiciel installé garde sa propre licence. Les polices Sora et Manrope sont sous licence SIL Open Font 1.1.

Pixel OS repose sur Debian, mais n'est ni édité ni approuvé par le projet Debian. Debian est une marque de Software in the Public Interest, Inc.
