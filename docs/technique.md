[Documentation de Pixel OS](../README.md) › **Guide technique**

# Guide technique

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Composants](#composants)
- [Organisation du code](#organisation-du-code)
- [Contenu de chaque module](#contenu-de-chaque-module)
- [La commande `pixel-os`](#la-commande-pixel-os)
- [Réglages du système](#réglages-du-système)
- [Plume](#plume)
- [Ajouter un logiciel à la liste](#ajouter-un-logiciel-à-la-liste)
- [Ce que fait la clé](#ce-que-fait-la-clé)
- [Fabriquer l'image vous-même](#fabriquer-limage-vous-même)
- [Installer sur une Debian 13 déjà installée](#installer-sur-une-debian-13-déjà-installée)

Comment Pixel OS est construit, réglé et fabriqué. Pour les techniciens et les curieux.

## Composants

Versions relevées sur la clé d'essai de la 0.9.3. Les mises à jour les font évoluer.

| Élément | Choix | Version |
|---|---|---|
| Base | Debian « Trixie », Intel et AMD 64 bits | 13 |
| Noyau | Linux | 6.12 |
| Services | systemd | 257 |
| Démarrage | GRUB, signé pour Secure Boot | 2.12 |
| Écran de démarrage | Plymouth, thème Pix | 24.004 |
| Connexion | SDDM | 0.21 |
| Bureau | LXQt, sur X11 | 2.1 |
| Fenêtres et effets | Xfwm4 et picom | 4.20 et 12.5 |
| Graphismes | Mesa | 25.0 |
| Son | PipeWire | 1.4 |
| Réseau | NetworkManager | 1.52 |
| Impression | CUPS | 2.4 |
| Paquets | APT et Flatpak | 3.0 et 1.16 |
| Fichiers | ext4 | |

## Organisation du code

Chaque dossier, sauf `cle-usb/`, est un module avec son `installer.sh`. Le même script sait se défaire avec `--retirer`.

| Dossier | Contenu |
|---|---|
| `cle-usb/` | La clé qui installe tout |
| `bureau/` | Bureau, apparences, thèmes et fonds d'écran |
| `belgique/` | Carte d'identité, signature et favoris belges |
| `bienvenue/` | Les premiers réglages, expliqués par Pix |
| `systeme/` | VLC, pilotes, mises à jour, mémoire et démarrage |
| `logiciels/` | Sauvegarde, téléphone, aide à la vue, et la liste à cocher |
| `plume/` | Plume, vérifié puis installé |
| `infos/` | Aide et mentions légales |
| `plymouth/` | Le démarrage avec Pix |

## Contenu de chaque module

La clé contient le résultat de ces huit étapes. Sur une Debian 13 déjà installée, `sudo ./installer.sh` les refait par Internet. Chacune peut aussi se lancer seule, par exemple `sudo ./plume/installer.sh`.

### Système (`systeme/`)

- VLC et les codecs (MP3, vidéo), les pilotes Wi-Fi, son et vidéo, et les correctifs des processeurs Intel et AMD.
- Les mises à jour automatiques chaque jour, depuis le serveur Debian le plus proche, sans jamais imposer de redémarrage. Celles du cœur du système servent au prochain allumage.
- La mémoire compressée, l'entretien des disques SSD et des journaux limités à 200 Mo.
- Les pilotes propres au PC, par `bienvenue/pixel-os-pilotes`, seulement avec `sudo ./installer.sh`. Sur la clé, c'est Pix qui le propose.
- Un démarrage allégé : seuls les pilotes de la carte graphique du PC sont chargés à l'allumage. Les autres restent sur le disque.
- Trois modes d'énergie, selon ce que l'ordinateur accepte : Économie, Normal et Rapide.

### Logiciels (`logiciels/`)

- La sauvegarde des documents (Déjà Dup) et le retour en arrière du système (Timeshift). Rien n'est sauvegardé tant que vous ne les avez pas réglés.
- Le lien avec le téléphone (KDE Connect), l'aide à la vue et la création de clés USB.
- « Ajouter des logiciels », une liste à cocher qui installe tout d'un coup.

### Belgique (`belgique/`)

- Le logiciel eID vient du dépôt officiel de l'État, `files.eid.belgium.be`, et se met à jour avec le système. `eid.gpg` est la copie de sa clé, qui sert à vérifier le premier paquet.
- `beidconnect.deb` est le module de signature de l'État. Il n'existe pas encore en paquet Debian officiel : nous le compilons depuis [son code](https://github.com/Fedict/fts-beidconnect), sans le modifier. `belgique/beidconnect.sh` permet de le refaire. L'extension vient du Chrome Web Store.
- `favoris.txt` contient les favoris. Ils sont ajoutés une seule fois, sans toucher à ceux qui existent.
- La fenêtre « Mises à jour » est `bureau/ecrans/maj.py`. Elle cherche sans rien changer, et installe par le même service.
- Le message qui propose chaque version est `bureau/ecrans/avis.py`. Il cherche 45 secondes après l'ouverture de session, puis toutes les deux heures. Il lit la page de la version, remplie depuis `docs/versions.md` : la ligne « Type : correction », « Type : nouveautés » ou « Type : nouveautés et corrections », puis les débuts en gras. L'action « Mise à jour » refuse une version sans eux.
- `Pixel-OS-mise-a-jour.deb`, joint à chaque version et fabriqué par `maj/fabriquer.sh`, contient l'habillage seul, sans Internet, à partir de la 0.9.4.
- `maj/Mettre-a-jour-Pixel-OS.desktop`, joint à chaque version, met à jour un Pixel OS d'avant la 0.9.6. Il lance `maj/lanceur.sh`, puis `mise-a-jour.sh`.

### Bureau (`bureau/`)

- Internet (Brave), courriel, tableur et présentations (LibreOffice), photos, musique, vidéos, appareil photo, scanner, imprimantes, Bluetooth et captures d'écran.
- La Logithèque, avec les applications de Debian et de Flathub (Flatpak), mises à jour toutes seules.
- Sept apparences (Pixel OS, Givre, Obsidienne, Prisme, façon Windows 10, façon Windows 11, façon Mac) en clair ou en sombre, trois familles d'icônes, et quatre-vingt-dix-sept fonds d'écran : Réglages, puis « Apparence », « Clair ou sombre » ou « Fonds d'écran ».
- Pas de mot de passe pour les gestes courants : la liste est dans `40-pixel-os.rules`. Elle ne vaut que devant l'écran, pour un compte administrateur. Un programme malveillant déjà lancé dans la session pourrait donc installer un logiciel de Debian ou de Flathub sans le demander.
- Un menu réduit à l'essentiel. Terminal, dessin, archives, lecteur PDF et réglages techniques reviennent avec Réglages, « Outils avancés ».
- Les couleurs, les polices et les icônes de Pixel OS, sans modifier les fichiers des paquets Debian.

### Accueil (`bienvenue/`)

- À la première ouverture, Pix explique les réglages et laisse choisir : mot de passe, Internet, apparence, aides à la vue, énergie, outils et logiciels.
- Il n'envoie rien. Les choix restent dans le dossier personnel.

L'étape « Pilotes » lance `pixel-os-pilotes`, sans mot de passe. Il installe les micrologiciels que le noyau a réclamés, le pilote NVIDIA que `nvidia-detect` recommande et `broadcom-sta-dkms` pour les BCM4352, BCM4360 et BCM43142. `--cherche` dit ce qui serait installé. Un pilote qui ne se construit pas est retiré.

La page « Réparer » n'apparaît qu'avec `pixel-os-bienvenue --etape Réparer`. Elle vérifie sans droits, puis lance `pixel-os-repare` avec les seuls noms en panne (`internet`, `imprimantes`, `maj`, `place`) ; le son se relance dans la session.

L'étape « Windows » (`pixel-os-bienvenue --etape Windows`) lance `pixel-os-windows`, sans droits : il ouvre les partitions NTFS en lecture seule par udisks, mesure, puis copie ce qui est choisi. Chaque fichier garde un nom provisoire jusqu'à la fin de sa copie. `essais/windows.py` l'essaie sur un faux disque.

L'étape « Protection » lance `pixel-os-protection`, avec le mot de passe. `pare-feu` allume `ufw` : rien n'entre, tout sort, sauf KDE Connect depuis le réseau de la maison. `vpn` ajoute le dépôt officiel de Proton VPN, après contrôle de son empreinte. Un pare-feu déjà allumé n'est pas modifié.

`pixel-os-protection retour` règle Timeshift (copie `rsync` sur le disque du système, sans `/home` ni `/root`) et crée un premier point. Ensuite, `apt-daily-upgrade.service` appelle `pixel-os-protection avant` : un point par jour au plus, seulement s'il y a des paquets à mettre à jour et 10 Go libres. Un échec ne retarde pas les correctifs. Un Timeshift déjà réglé n'est pas modifié.

### Traitement de texte (`plume/`)

- Plume, vérifié avant d'être installé. S'il est abîmé, l'installation s'arrête.
- Il ouvre d'office les documents Word, OpenDocument, RTF, texte et PDF.
- Il fonctionne sans Internet et sans compte. LibreOffice Writer n'est pas installé : Plume le remplace.
- Le détail est [plus bas](#plume).

### Aide (`infos/`)

- La page « Aide et contact » : coordonnées, mot de passe, vie privée et mentions légales.

### Démarrage (`plymouth/`)

- L'écran où Pix salue.

## La commande `pixel-os`

Elle change dans un terminal ce que les menus changent à la souris.

```sh
pixel-os apparence windows   # gnome, givre, obsidienne, prisme, windows, windows11 ou mac
pixel-os icones auto         # auto, pix, windows ou mac
pixel-os theme sombre        # clair ou sombre
pixel-os fonds ~/Images/photo.jpg
pixel-os dossiers bleu       # turquoise, violet, rose, rouge, orange, jaune, vert, gris ou noir
pixel-os outils oui          # montre les outils avancés
pixel-os vue magnus oui      # redshift, magnus, onboard ou orca
pixel-os energie power-saver # balanced ou performance
```

## Réglages du système

| Fichier | Rôle |
|---|---|
| `/etc/apt/sources.list.d/pixel-os.sources` | Micrologiciels et pilotes des fabricants |
| `/etc/apt/apt.conf.d/52pixel-os` | Mises à jour quotidiennes, sans redémarrage |
| `/etc/systemd/zram-generator.conf.d/pixel-os.conf` | Mémoire compressée : la moitié de la mémoire, 4 Go au plus |
| `/etc/systemd/journald.conf.d/pixel-os.conf` | Journaux limités à 200 Mo |
| `/etc/sysctl.d/90-pixel-os.conf` | Usage de la mémoire compressée |
| `/etc/initramfs-tools/hooks/pixel-os-leger` | Démarrage allégé |
| `~/.config/pixel-os/` | Choix de l'utilisateur |

## Plume

Tout tient dans [`plume/installer.sh`](../plume/installer.sh).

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

> Ces deux lignes servent à la clé. Sur un ordinateur installé, `pixel-os-maj` prend chaque jour la dernière version publiée de Plume.

## Ajouter un logiciel à la liste

« Ajouter des logiciels » marche aussi dans un terminal, sur toute Debian 13 :

```sh
./logiciels/pixel-os-logiciels                       # la liste à cocher
./logiciels/pixel-os-logiciels qbittorrent bitwarden # directement par leur nom
```

Pour proposer un logiciel de plus, ajoutez une ligne à [`logiciels/liste.txt`](../logiciels/liste.txt). Il peut venir de Debian ou de Flathub.

## Ce que fait la clé

1. Elle démarre Pixel OS depuis la clé et affiche Pix. « Essayer sans installer » s'arrête là : le bureau tourne en mémoire, et les étapes suivantes n'ont pas lieu.
2. Elle cherche les disques internes. Les disques USB ne sont jamais proposés.
3. **Avec un seul disque, vide**, elle l'efface et crée les partitions de démarrage et du système.
4. **Avec Windows**, elle demande quoi faire. S'il est gardé, elle crée ses partitions dans la place vide, dont une partition de démarrage à elle, puis ajoute Windows et les autres systèmes à son menu. `maj/pixel-os-demarrage` les cherche : `--liste` montre ce qu'il trouve. En UEFI, chaque système est lancé par son propre programme de démarrage ; sur un ancien PC, par `os-prober`.
5. Elle copie le système, installe le démarrage, puis éteint l'ordinateur.

## Fabriquer l'image vous-même

Le numéro de l'étiquette choisit ce que GitHub fabrique. Le fichier `version` doit porter le même.

| Étiquette | Exemple | Résultat |
|---|---|---|
| Trois nombres | `v0.9.8` | La mise à jour en quelques minutes ([`mise-a-jour.yml`](../.github/workflows/mise-a-jour.yml)), puis une nouvelle clé en moins d'une heure |
| Quatre nombres | `v0.9.8.1` | La mise à jour seule. La clé de la version d'avant est recopiée, pour que le lien de téléchargement marche toujours |

GitHub fabrique `pixel-os.iso` à chaque version complète ([`iso.yml`](../.github/workflows/iso.yml)). Pour la refaire sur un PC Debian ou Ubuntu avec 15 Go libres, dans le dossier de Pixel OS :

```sh
sudo apt install debootstrap debian-archive-keyring squashfs-tools xorriso curl
sudo ./cle-usb/fabriquer.sh
```

## Mises à jour signées

Les mises à jour viennent de GitHub, par une connexion chiffrée. Une signature ajoute une seconde serrure : même avec l'accès au dépôt, personne ne peut envoyer une mise à jour sans la clé de l'ASBL. Elle s'active quand la clé existe :

1. Sur un ordinateur de l'ASBL, `sh maj/creer-cle.sh` crée la clé secrète, hors du dépôt, et `maj/cle-publique.pem`.
2. Le contenu de la clé secrète va dans le secret GitHub `SIGNATURE_MAJ`, et sur deux clés USB rangées à deux endroits.
3. `maj/cle-publique.pem` entre dans le dépôt. Dès la version suivante, `mise-a-jour.yml` signe, et les ordinateurs qui ont reçu cette clé refusent tout le reste.

La clé secrète ne se met jamais dans le dépôt, un message ou une conversation. Perdue, les ordinateurs n'acceptent plus de mise à jour automatique : il faut ouvrir `Pixel-OS-mise-a-jour.deb` sur chacun.

Limite : GitHub signe lui-même, avec le secret. Un pirate qui peut modifier les actions du dépôt pourrait donc s'en servir. La double authentification du compte GitHub reste la première protection.

## Installer sur une Debian 13 déjà installée

Il faut une **Debian 13 en 64 bits** fraîchement installée, puis une seule commande, lancée depuis le dossier de Pixel OS :

```sh
sudo ./installer.sh
```

`sudo ./installer.sh --retirer` enlève l'habillage et les réglages. Les logiciels installés restent.

---

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/technique.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
