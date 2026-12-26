<div align="center">

# Documentation de Pixel OS

**Le système d'exploitation de l'[ASBL Pixel's](https://www.asblpixels.be). La simplicité pour tous, sans rien sacrifier.**

<img src="docs/demarrage.gif" width="600" alt="Écran de démarrage de Pixel OS : le robot Pix lève le bras et salue, avec le texte « Bonjour ! Votre ordinateur démarre »">

Version 0.9 · Basé sur Debian 13 « Trixie » · En français · Gratuit, code libre

**[Télécharger](https://github.com/asblPixels/Pixel-OS-/releases/latest) · [Installer](docs/installation.md) · [Obtenir de l'aide](#aide-et-contact)**

</div>

Pixel OS est un système d'exploitation complet pour PC : bureau, applications, pilotes, mises à jour et aide. Il donne une seconde vie aux ordinateurs que Windows 11 refuse, et s'utilise sans rien connaître à l'informatique.

> [!WARNING]
> **En construction.** Pixel OS n'a pas encore été essayé sur un vrai PC. Ne l'installez pas sur un ordinateur dont les données ne sont pas sauvegardées.

## Documentation utilisateur

<table>
<tr>
<td width="33%" valign="top"><h3><a href="docs/decouvrir.md">Découvrir</a></h3>Ce que c’est, pour qui, et à quoi il ressemble.</td>
<td width="33%" valign="top"><h3><a href="docs/installation.md">Installer</a></h3>Préparer la clé, installer, garder Windows à côté.</td>
<td width="33%" valign="top"><h3><a href="docs/utiliser.md">Utiliser</a></h3>Les gestes de tous les jours, les applications, les sauvegardes.</td>
</tr>
<tr>
<td width="33%" valign="top"><h3><a href="docs/depannage.md">Dépanner</a></h3>Un problème, une solution.</td>
<td width="33%" valign="top"><h3><a href="docs/versions.md">Notes de version</a></h3>Les nouveautés et les problèmes connus.</td>
<td width="33%" valign="top"><h3><a href="#aide-et-contact">Aide et contact</a></h3>Parler à quelqu’un, à Boussu.</td>
</tr>
</table>

## Documentation technique et projet

<table>
<tr>
<td width="33%" valign="top"><h3><a href="docs/technique.md">Guide technique</a></h3>Composants, réglages, commandes et fabrication de l’image.</td>
<td width="33%" valign="top"><h3><a href="docs/contribuer.md">Contribuer</a></h3>Essayer, signaler, corriger, coder.</td>
<td width="33%" valign="top"><h3><a href="docs/licences.md">Licences</a></h3>Les 1 591 paquets, leurs auteurs et leurs licences.</td>
</tr>
</table>

## En un coup d'œil

<img src="docs/bureau.png" width="800" alt="Bureau bleu et sarcelle avec Pix qui salue, une barre fine en haut avec Activités, la date et l'heure, et un dock arrondi en bas">

- **Prêt dès le premier démarrage** : Plume, LibreOffice, Brave, Thunderbird et VLC sont déjà là.
- **Trois apparences** : Pixel OS, façon Windows 10 ou façon Mac, en clair ou en sombre.
- **Mises à jour automatiques**, sans redémarrage imposé.
- **Aucun compte à créer**, aucune donnée envoyée à l'ASBL.
- **Pix vous guide** : le robot de l'ASBL explique chaque réglage.

[Toutes les images](docs/decouvrir.md#en-images)

## Installer

> **L'installation efface tout le contenu de l'ordinateur**, sauf si vous [gardez Windows à côté](docs/installation.md#garder-windows-à-côté). Sauvegardez d'abord vos fichiers.

1. Téléchargez **[pixel-os.iso](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso)**.
2. Écrivez-le sur une clé USB de 4 Go ou plus avec [balenaEtcher](https://etcher.balena.io).
3. Démarrez l'ordinateur sur la clé et appuyez sur Enter.

L'identifiant est `pixel` et le mot de passe `pixel` : changez-le au premier démarrage. Tout est détaillé dans [Installer Pixel OS](docs/installation.md).

## État du projet

| | |
|---|---|
| ✅ Vérifié sur PC virtuels | Fabrication de la clé, installation et premier démarrage (BIOS, UEFI et Secure Boot), installation à côté d'un Windows simulé, bureau, trois apparences, applications d'office |
| ⏳ À vérifier sur de vrais PC | Un vrai Windows à côté, BitLocker, Wi-Fi, son, veille, batterie et modes d'énergie, liaison avec un téléphone, luminosité, stabilité de Brave, dictée de Plume, imprimantes et scanners, pilote NVIDIA |

## Aide et contact

**ASBL Pixel's**, Rue Alfred Dendal (B) 56, 7300 Boussu, Belgique<br>
Numéro d'entreprise : BE 1013.334.947<br>
[+32 456 96 03 28](tel:+32456960328) · [infos@asblpixels.be](mailto:infos@asblpixels.be) · [www.asblpixels.be](https://www.asblpixels.be)

Prenez rendez-vous avant d'apporter un appareil.

## Crédits et remerciements

Pixel OS assemble et habille le travail de milliers de personnes. **Sans elles, il n'existerait pas. Merci à toutes et à tous**, y compris à celles et ceux que cette page ne nomme pas : développeurs, traducteurs, graphistes, testeurs, rédacteurs, donateurs et hébergeurs de miroirs.

### Debian 13 « Trixie », la base de tout

Merci à **Ian Murdock**, qui a fondé Debian en 1993, et aux bénévoles du [projet Debian](https://www.debian.org), qui préparent, vérifient et mettent à jour presque tous les logiciels de Pixel OS. Merci à **Linus Torvalds** et aux contributeurs du [noyau Linux](https://www.kernel.org), ainsi qu'à **Richard Stallman**, au [projet GNU](https://www.gnu.org) et à la Free Software Foundation, pour les outils et les licences qui rendent tout cela possible.

<details>
<summary><b>Plume</b></summary>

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

</details>

<details>
<summary><b>Le bureau et les applications</b></summary>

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

</details>

<details>
<summary><b>Sous le capot</b></summary>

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

</details>

### La liste complète

**[Tous les paquets installés, avec leurs auteurs et leurs licences](docs/licences.md)** : 1 591 paquets, issus de 945 projets. Sur un ordinateur Pixel OS, le texte d'origine de chaque licence se trouve dans `/usr/share/doc/`.

### Pixel OS

Pixel OS est imaginé, dirigé et publié par l'**ASBL Pixel's**, à Boussu :

- **Mehdy Sghaiar**, président-directeur, à l'origine du projet
- **Stéphane Quain**, administrateur, pour sa contribution à Plume

Une grande partie du travail (code, habillage, documentation et essais sur PC virtuels) a été réalisée avec [Claude Code](https://claude.com/claude-code), l'assistant de programmation d'Anthropic, sous la direction de l'association.

Un oubli ou une erreur dans ces crédits ? [Dites-le-nous](#aide-et-contact), nous corrigerons.

## Licence

Le code de Pixel OS est sous [GNU GPL version 3](LICENSE). Chaque logiciel installé garde [sa propre licence](docs/licences.md). La police Exo 2, fournie avec Pixel OS, est sous licence [SIL Open Font 1.1](bureau/partage/fonts/truetype/pixel-os/OFL-Exo2.txt).

Pixel OS repose sur Debian, mais n'est ni édité ni approuvé par le projet Debian. Debian est une marque de Software in the Public Interest, Inc. GNOME, Windows et Mac appartiennent à leurs propriétaires : les apparences s'en inspirent, sans reprendre leurs logos ni leurs images.
