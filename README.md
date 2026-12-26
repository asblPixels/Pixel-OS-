<div align="center">

# Pixel OS

**La simplicité pour tous, sans rien sacrifier.**

<img src="docs/demarrage.gif" width="600" alt="Écran de démarrage de Pixel OS : le robot Pix lève le bras et salue, avec le texte « Bonjour ! Votre ordinateur démarre »">

Un ordinateur en français, prêt à l'emploi, par l'[ASBL Pixel's](https://www.asblpixels.be) à Boussu.

[En images](#en-images) · [Au quotidien](#au-quotidien) · [Installer](#installer) · [État du projet](#état-du-projet) · [Aide](#aide-et-contact) · [Crédits](#crédits-et-remerciements)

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
| Apparence | Selon le bureau choisi | Trois au choix, en clair ou en sombre, et vingt et un fonds d'écran |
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

LibreOffice complète Plume pour les tableaux et les présentations. Au premier lancement, Plume prend le thème clair ou sombre du bureau. Le détail de l'intégration est [plus bas](#comment-plume-est-intégré).

### Trois apparences

Pixel OS (façon GNOME), façon Windows 10 ou façon Mac. Le changement est immédiat, sans redémarrer.

<table>
<tr><td><img src="docs/bureau.png" alt="Façon GNOME : barre sombre en haut et dock en bas"></td><td><img src="docs/windows.png" alt="Façon Windows 10 : barre des tâches en bas, menu ouvert à gauche"></td><td><img src="docs/mac.png" alt="Façon Mac : barre claire en haut, dock clair et boutons ronds à gauche de la fenêtre"></td></tr>
<tr><td align="center"><b>Pixel OS</b></td><td align="center"><b>Façon Windows 10</b></td><td align="center"><b>Façon Mac</b></td></tr>
</table>

### Clair ou sombre

Un clic sur « Clair ou sombre », dans les applications, et tout le bureau change : barre, menus, fenêtres, LibreOffice, Brave et courriel. Le choix est gardé d'une fois à l'autre.

<table>
<tr><td width="50%"><img src="docs/fichiers.png" alt="Fenêtre Fichiers en thème clair, avec les dossiers Documents, Images, Musique, Téléchargements et Vidéos"></td><td width="50%"><img src="docs/sombre.png" alt="La même fenêtre en thème sombre, sur un fond d'écran de nuit"></td></tr>
<tr><td align="center"><b>Clair</b></td><td align="center"><b>Sombre</b></td></tr>
</table>

Une application déjà ouverte peut demander d'être fermée puis rouverte pour changer tout à fait.

### Vingt et un fonds d'écran

Quinze avec Pix : l'espace, la plage, un terril du Borinage, l'atelier, Noël… Et six plus sobres, qui ont chacun leur version de jour et de nuit : Pixels, Collines, Terrils, Vagues, Aurore et Uni.

<img src="docs/fonds.jpg" width="800" alt="Galerie des vingt et un fonds d'écran">

### Et le reste

<table>
<tr><td width="33%"><img src="docs/tableur.png" alt="Tableur LibreOffice ouvert sur un petit budget"></td><td width="33%"><img src="docs/connexion.png" alt="Écran de connexion avec l'heure, un champ pour le nom, un champ pour le mot de passe et Pix"></td><td width="33%"><img src="docs/a-propos.png" alt="Page d'aide avec le téléphone, l'e-mail, le site et les mentions légales de l'ASBL Pixel's"></td></tr>
<tr><td align="center"><b>Tableur</b> : LibreOffice, prêt à servir</td><td align="center"><b>Connexion</b> : seulement si vous fermez la session</td><td align="center"><b>Aide et contact</b> : nos coordonnées et les mentions légales</td></tr>
</table>

## Comment Plume est intégré

Pour les techniciens : tout tient dans [`plume/installer.sh`](plume/installer.sh).

1. **La version est fixée** dans le script (`version`), avec l'empreinte SHA-256 du fichier (`somme`).
2. **Le paquet** `plume_…_amd64.deb` (environ 280 Mo) vient des [versions publiées de Plume](https://github.com/asblPixels/Plume/releases). Sans Internet, déposez-le à côté du script.
3. **L'empreinte est vérifiée.** Si le fichier est abîmé ou modifié, rien n'est installé.
4. **`apt` l'installe** dans `/opt/Plume`, avec ce dont il a besoin. Une version égale ou plus récente déjà présente n'est pas remplacée.
5. **Les types de fichiers** sont associés à Plume dans `/etc/xdg/lxqt-mimeapps.list`. Le script n'y touche que ses propres lignes, et le choix de l'utilisateur passe avant.

La clé USB contient déjà le résultat : Plume y est installé pendant sa fabrication, et fonctionne donc sans Internet dès le premier démarrage.

| Pour… | Faites |
|---|---|
| Installer Plume seul, sur Debian 13 | `sudo ./plume/installer.sh` |
| Passer à une nouvelle version | Changez `version` et `somme` (dans `SHA256SUMS.txt` de la version publiée), puis relancez le script |
| Le retirer | `sudo ./plume/installer.sh --retirer` : vos documents ne sont pas touchés |

> Plume n'est pas encore mis à jour automatiquement avec le reste du système : chaque nouvelle version passe par ces deux lignes.

## Pix vous accueille

À la première ouverture, [Pix](bienvenue/) présente les réglages, étape par étape : mot de passe, Internet, apparence, confort, énergie, outils et logiciels. Chaque option dit à quoi elle sert et ce qu'il faut savoir avant de l'activer. Rien n'est obligatoire, et on va d'une étape à l'autre dans l'ordre que l'on veut.

« Plus tard » le fait revenir à la prochaine ouverture. Pour le revoir ensuite : Réglages, puis « Premiers réglages ».

## Ajouter des logiciels d'un coup

« Ajouter des logiciels » montre une liste. On coche, on clique sur « Installer », on tape son mot de passe, et tout s'installe seul. Aujourd'hui, la liste propose qBittorrent et Bitwarden.

Le même script marche dans un terminal, sur toute Debian 13 :

```sh
./logiciels/pixel-os-logiciels                       # la liste à cocher
./logiciels/pixel-os-logiciels qbittorrent bitwarden # directement par leur nom
```

Pour proposer un logiciel de plus, ajoutez une ligne à [`logiciels/liste.txt`](logiciels/liste.txt). Il peut venir de Debian ou de Flathub.

## Au quotidien

| Pour… | Faites |
|---|---|
| Écrire une lettre | Plume, dans la barre du bas |
| Lire ou modifier un PDF | Double-clic sur le fichier, puis « Modifier le PDF » |
| Voir toutes les applications | Touche Windows, ou « Activités » en haut à gauche |
| Revoir les explications de Pix | « Premiers réglages », dans les applications |
| Changer l'apparence ou le fond d'écran | « Apparence » ou « Fonds d'écran », dans les applications |
| Passer du thème clair au thème sombre | « Clair ou sombre », dans les applications |
| Se connecter au Wi-Fi | Icône réseau, près de l'heure |
| Ajouter une application | « Ajouter des logiciels » : cochez, puis « Installer ». Ou « Logithèque », pour tout le reste |
| Sauvegarder ses documents | « Sauvegarder mes documents » |
| Revenir à un système qui marchait | « Remettre le système comme avant », après y avoir créé un premier point de retour |
| Échanger avec son téléphone | « Mon téléphone », avec l'application KDE Connect sur le téléphone et le même Wi-Fi |
| Mieux voir l'écran | « Aide à la vue » : loupe, lecture à voix haute, clavier à l'écran, lumière douce le soir |
| Faire durer la batterie | « Énergie », puis « Économie » |
| Écrire une image ISO sur une clé | « Créer une clé USB » |
| Faire une capture d'écran | Touche Impr. écran |
| Retrouver le terminal, le dessin ou les réglages techniques | Réglages, « Outils avancés » |
| Éteindre | Bouton en haut à droite (Pixel OS), logo en haut à gauche (Mac), menu Démarrer (Windows 10) |

Les mises à jour se font seules, chaque jour.

## Installer

**Il vous faut** un PC Intel ou AMD en 64 bits avec un disque interne d'au moins 15 Go. Nos essais utilisent 3 Go de mémoire.

### Avec une clé USB

> **L'installation efface tout le contenu de l'ordinateur**, sauf si vous [gardez Windows à côté](docs/installation.md#garder-windows-à-côté). Sauvegardez d'abord vos fichiers.

Tout se prépare depuis **Windows**, Mac ou Linux. Il faut une clé USB de 4 Go ou plus : elle sera effacée.

1. Téléchargez **[pixel-os.iso](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso)**. Tout est dedans, Debian compris.
2. Installez [balenaEtcher](https://etcher.balena.io), choisissez le fichier, puis la clé, et cliquez sur « Flash ». Si Windows propose ensuite de formater la clé, répondez **Annuler**.
3. Démarrez l'ordinateur sur la clé et appuyez sur Enter.

<img src="docs/installation.png" width="800" alt="Trois temps de l'installation : Pix invite à appuyer sur Enter, la barre de progression avance, puis « C'est prêt ! Retirez la clé »">

C'est tout : ni compte, ni Internet. Si Windows est là, Pix demande d'abord s'il faut le garder. L'ordinateur s'éteint quand il est prêt. Retirez la clé et rallumez-le.

L'identifiant est `pixel` et le mot de passe `pixel`. **Changez ce mot de passe** : Pix vous le propose à la première ouverture.

Chaque étape est détaillée dans [L'installation, étape par étape](docs/installation.md), avec [la préparation de la clé sous Windows](docs/installation.md#préparer-la-clé-sous-windows).

### Fabriquer l'image vous-même

GitHub fabrique `pixel-os.iso` à chaque version publiée ([`iso.yml`](.github/workflows/iso.yml)). Pour la refaire sur un PC Debian ou Ubuntu avec 15 Go libres, dans le dossier de Pixel OS :

```sh
sudo apt install debootstrap debian-archive-keyring squashfs-tools xorriso curl
sudo ./cle-usb/fabriquer.sh
```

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
| ⏳ À vérifier sur de vrais PC | Wi-Fi, son, veille, batterie et modes d'énergie, liaison avec un téléphone, luminosité, stabilité de Brave, dictée de Plume, imprimantes et scanners, pilote NVIDIA, Secure Boot |

| Dossier | Contenu |
|---|---|
| `cle-usb/` | La clé qui installe tout |
| `bureau/` | Bureau, apparences, thèmes et fonds d'écran |
| `bienvenue/` | Les premiers réglages, expliqués par Pix |
| `systeme/` | VLC, pilotes, mises à jour, mémoire et démarrage |
| `logiciels/` | Sauvegarde, téléphone, aide à la vue, et la liste à cocher |
| `plume/` | Plume, vérifié puis installé |
| `infos/` | Aide et mentions légales |
| `plymouth/` | Le démarrage avec Pix |

## Aide et contact

**ASBL Pixel's**, Rue Alfred Dendal (B) 56, 7300 Boussu, Belgique<br>
Numéro d'entreprise : BE 1013.334.947<br>
[+32 456 96 03 28](tel:+32456960328) · [infos@asblpixels.be](mailto:infos@asblpixels.be) · [www.asblpixels.be](https://www.asblpixels.be)

Prenez rendez-vous avant d'apporter un appareil.

## Crédits et remerciements

Pixel OS assemble et habille le travail de milliers de personnes. **Sans elles, il n'existerait pas. Merci à toutes et à tous**, y compris à celles et ceux que cette page ne nomme pas : développeurs, traducteurs, graphistes, testeurs, rédacteurs, donateurs et hébergeurs de miroirs.

### Debian 13 « Trixie », la base de tout

Merci à **Ian Murdock**, qui a fondé Debian en 1993, et aux bénévoles du [projet Debian](https://www.debian.org), qui préparent, vérifient et mettent à jour presque tous les logiciels de Pixel OS. Merci à **Linus Torvalds** et aux contributeurs du [noyau Linux](https://www.kernel.org), ainsi qu'à **Richard Stallman**, au [projet GNU](https://www.gnu.org) et à la Free Software Foundation, pour les outils et les licences qui rendent tout cela possible.

### Plume

[Plume](https://github.com/asblPixels/Plume) est créé par l'**ASBL Pixel's** et publié sous licence **MIT**. Merci à **Stéphane Quain** pour sa contribution à la conception graphique, au code et aux outils PDF. Plume s'appuie sur :

| Composant | Auteurs | Licence |
|---|---|---|
| [Electron](https://www.electronjs.org) et [Chromium](https://www.chromium.org) | OpenJS Foundation, The Chromium Authors et contributeurs | MIT ; BSD-3-Clause et autres |
| [PDF.js](https://mozilla.github.io/pdf.js/) | Mozilla et contributeurs | Apache 2.0 |
| [pdf-lib](https://pdf-lib.js.org) | Andrew Dillon et contributeurs | MIT |
| [fontkit](https://github.com/foliojs/fontkit) | Devon Govett et contributeurs | MIT |
| [jsPDF](https://github.com/parallax/jsPDF) | James Hall et contributeurs | MIT |
| [html2canvas](https://html2canvas.hertzen.com) | Niklas von Hertzen et contributeurs | MIT |
| [JSZip](https://stuk.github.io/jszip/) | Stuart Knightley et contributeurs | MIT |
| [Tesseract](https://github.com/tesseract-ocr/tesseract) et [tesseract.js](https://github.com/naptha/tesseract.js) | Google et la communauté Tesseract ; Jerome Wu, Kevin Kwok, Guillermo Webster et contributeurs | Apache 2.0 |
| [Vosk](https://alphacephei.com/vosk/) (dictée) | Alpha Cephei et contributeurs | Apache 2.0 |
| [node-forge](https://github.com/digitalbazaar/forge) | Digital Bazaar et contributeurs | BSD-3-Clause |
| [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator) | Kazuhiko Arase et contributeurs | MIT |
| [jsQR](https://github.com/cozmo/jsQR) | Cozmo et contributeurs | Apache 2.0 |
| [Lucide](https://lucide.dev) (icônes) | Lucide Contributors | ISC |
| Polices Playwrite FR, Andika, OpenDyslexic, Comic Neue, Atkinson Hyperlegible, Lexend, Marelle, Borel et Outfit | TypeTogether, SIL International, Abbie Gonzalez, Craig Rozynski, Braille Institute, Bonnie Shaver-Troup et leurs autres auteurs | SIL OFL 1.1 |

Le détail est tenu à jour dans les [crédits de Plume](https://github.com/asblPixels/Plume/blob/main/docs/licence-et-credits.md).

### Le bureau et les applications

La licence indiquée est la principale. La [liste complète](docs/licences.md) donne toutes les autres.

| Logiciel | Rôle | Auteurs | Licence |
|---|---|---|---|
| [LXQt](https://lxqt-project.org) | Bureau, barre, réglages, terminal, archives, captures d'écran | L'équipe LXQt, l'équipe Razor-qt | LGPL 2.1+, GPL 2+ |
| [PCManFM-Qt](https://github.com/lxqt/pcmanfm-qt) et [LXImage-Qt](https://github.com/lxqt/lximage-qt) | Fichiers et images | Hong Jen Yee (PCMan), Andriy Grytsenko, l'équipe LXQt | GPL 2+ |
| [Xfwm4](https://docs.xfce.org/xfce/xfwm4/start) | Fenêtres | Olivier Fourdan et l'équipe Xfce | GPL 2+ |
| [picom](https://github.com/yshui/picom) | Ombres et transparence | Yuxuan Shui, Keith Packard et contributeurs | MIT, MPL 2.0 |
| [Rofi](https://github.com/davatorium/rofi) | Menus | Dave Davenport et contributeurs | MIT |
| [Plank](https://gitlab.gnome.org/ricotz/plank/) | Dock | Robert Dyer, Rico Tzschichholz, Michal Hruby | GPL 3+ |
| [Qt](https://www.qt.io) | Interface | The Qt Company et contributeurs | LGPL 3 |
| [Kvantum](https://github.com/tsujan/Kvantum) | Style des applications ; notre thème dérive de KvYaru | Pedram Pourang (Tsu Jan) | GPL 3+ |
| [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) | Icônes, dont certaines recolorées par nos soins | Alexey Varfolomeev, Sergei Eremenko et l'équipe Papirus | GPL 3 |
| [Exo 2](https://github.com/googlefonts/Exo-2.0) | Police | The Exo 2 Project Authors | SIL OFL 1.1 |
| [SDDM](https://github.com/sddm/sddm), [Plymouth](https://www.freedesktop.org/wiki/Software/Plymouth), [i3lock](https://i3wm.org/i3lock/) | Connexion, écran de démarrage, verrouillage | Abdurrahman Avcı ; Ray Strode, Charlie Brej ; Michael Stapelberg ; et contributeurs | GPL 2+ ; GPL 2+ ; BSD-3-Clause |
| [Brave](https://brave.com) | Internet | Brave Software et contributeurs | MPL 2.0 |
| [Thunderbird](https://www.thunderbird.net) | Courrier | Mozilla et la communauté Thunderbird | MPL 2.0 |
| [LibreOffice](https://www.libreoffice.org) | Tableur et présentations | The Document Foundation et contributeurs | MPL 2.0 |
| [VLC](https://www.videolan.org/vlc/) et [x264](https://www.videolan.org/developers/x264.html) | Films et musique | VideoLAN et contributeurs | GPL 2+ |
| [FFmpeg](https://ffmpeg.org) et [GStreamer](https://gstreamer.freedesktop.org) | Lecture des formats, dont le MP3 | Leurs contributeurs | LGPL 2.1+, GPL 2+ |
| [Flatpak](https://flatpak.org) et [Flathub](https://flathub.org) | Applications en plus | Alexander Larsson, Red Hat et contributeurs | LGPL 2.1+ |
| [Discover](https://apps.kde.org/discover/) et [KCalc](https://apps.kde.org/kcalc/) | Logithèque et calculatrice | La communauté KDE | GPL 2 ou 3 ; GPL 2+ |
| [qpdfview](https://launchpad.net/qpdfview) | PDF, en complément de Plume | Adam Reichold | GPL 2+ |
| [Simple Scan](https://apps.gnome.org/SimpleScan/) et [Cheese](https://wiki.gnome.org/Apps/Cheese) | Scanner et webcam | Le projet GNOME | GPL 3+ ; GPL 2+ |

### Sous le capot

| Logiciel | Rôle | Licence |
|---|---|---|
| [Noyau Linux](https://www.kernel.org) | Cœur du système | GPL 2 |
| [glibc, coreutils, bash, GRUB](https://www.gnu.org) | Outils de base et démarrage | LGPL 2.1+, GPL 3+ |
| [systemd](https://systemd.io) | Services | LGPL 2.1+ |
| [APT](https://tracker.debian.org/pkg/apt), [dpkg](https://wiki.debian.org/Teams/Dpkg), [unattended-upgrades](https://github.com/mvo5/unattended-upgrades) | Installation et mises à jour | GPL 2+ |
| [X.Org](https://www.x.org) et [Mesa](https://mesa3d.org) | Affichage | MIT |
| [PipeWire](https://pipewire.org), [WirePlumber](https://gitlab.freedesktop.org/pipewire/wireplumber), [BlueZ](http://www.bluez.org), [Blueman](https://github.com/blueman-project/blueman) | Son et Bluetooth | MIT ; MIT ; GPL 2+ ; GPL 3+ |
| [NetworkManager](https://networkmanager.dev) et [nm-tray](https://github.com/palinek/nm-tray) | Réseau et Wi-Fi | GPL 2+ |
| [CUPS et OpenPrinting](https://openprinting.github.io), [HPLIP](https://developers.hp.com/hp-linux-imaging-and-printing), [SANE](http://www.sane-project.org) | Imprimantes et scanners | Apache 2.0 ; GPL 2+ ; GPL 2+ |
| [NTFS-3G](https://github.com/tuxera/ntfs-3g/wiki) et [exfatprogs](https://github.com/exfatprogs/exfatprogs) | Clés USB et disques Windows | GPL 2+ ; GPL 2 |
| Micrologiciels Intel, AMD, NVIDIA, Realtek, Atheros, Broadcom, MediaTek | Wi-Fi, son et graphismes | **Non libres**, redistribuables |
| Pilote NVIDIA, seulement si la carte le demande | Graphismes | **Propriétaire**, licence NVIDIA |

La clé USB est fabriquée avec [debootstrap](https://wiki.debian.org/Debootstrap) (MIT), [live-boot](https://wiki.debian.org/DebianLive) (GPL 3+), [squashfs-tools](https://github.com/plougher/squashfs-tools) (GPL 2+) et [xorriso](https://www.gnu.org/software/xorriso/) (GPL 3+), puis essayée avec [QEMU](https://www.qemu.org) (GPL 2).

### La liste complète

**[Tous les paquets installés, avec leurs auteurs et leurs licences](docs/licences.md)** : plus de 1 400 paquets, issus de plus de 800 projets. Sur un ordinateur Pixel OS, le texte d'origine de chaque licence se trouve dans `/usr/share/doc/`.

### Pixel OS

Pixel OS est imaginé, dirigé et publié par l'**ASBL Pixel's**, à Boussu :

- **Mehdy Sghaiar**, président-directeur, à l'origine du projet
- **Stéphane Quain**, administrateur, pour sa contribution à Plume

Une grande partie du travail (code, habillage, documentation et essais sur PC virtuels) a été réalisée avec [Claude Code](https://claude.com/claude-code), l'assistant de programmation d'Anthropic, sous la direction de l'association.

Un oubli ou une erreur dans ces crédits ? [Dites-le-nous](#aide-et-contact), nous corrigerons.

## Licence

Le code de Pixel OS est sous [GNU GPL version 3](LICENSE). Chaque logiciel installé garde [sa propre licence](docs/licences.md). La police Exo 2, fournie avec Pixel OS, est sous licence [SIL Open Font 1.1](bureau/partage/fonts/truetype/pixel-os/OFL-Exo2.txt).

Pixel OS repose sur Debian, mais n'est ni édité ni approuvé par le projet Debian. Debian est une marque de Software in the Public Interest, Inc. GNOME, Windows et Mac appartiennent à leurs propriétaires : les apparences s'en inspirent, sans reprendre leurs logos ni leurs images.
