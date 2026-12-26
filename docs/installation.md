# L'installation, étape par étape

Un seul geste : appuyer sur Enter. Pix fait le reste, sans Internet. Il ne pose une question que si Windows est là ou s'il y a plusieurs disques. Le [README](../README.md#installer) résume tout en trois étapes.

> **L'installation efface tout le contenu de l'ordinateur**, sauf si vous [gardez Windows](#garder-windows-à-côté). Dans les deux cas, sauvegardez d'abord vos fichiers. Sur un portable, branchez le secteur.

## 1. Avec la clé USB

### Préparer la clé sous Windows

Il faut une clé USB de 4 Go ou plus. **Elle sera effacée**, elle aussi.

1. **Téléchargez** [pixel-os.iso](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso). Ne l'ouvrez pas et ne copiez pas le fichier sur la clé : cela ne suffit pas.
2. **Installez** [balenaEtcher](https://etcher.balena.io), un logiciel gratuit.
3. **Écrivez la clé** : « Flash from file » et choisissez `pixel-os.iso`, « Select target » et choisissez la clé, puis « Flash ». Etcher vérifie la copie à la fin.
4. **Windows propose de formater la clé ? Cliquez sur Annuler.** Il ne sait pas la lire, c'est normal.

Pour démarrer dessus depuis Windows 10 ou 11 : maintenez **Maj** en cliquant sur Redémarrer, puis « Utiliser un périphérique » et choisissez la clé.

Pour vérifier le téléchargement, dans PowerShell : `Get-FileHash pixel-os.iso`. Le résultat doit être le même que dans [pixel-os.iso.sha256](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso.sha256).

### Installer

<img src="installation.png" width="800" alt="Trois temps de l'installation : Pix invite à appuyer sur Enter, la barre de progression avance, puis « C'est prêt ! Retirez la clé »">

| Étape | Ce que vous faites |
|---|---|
| Allumez l'ordinateur avec la clé branchée | Si Windows démarre, éteignez, puis rallumez en appuyant sur la touche de choix du démarrage, souvent F9, F11 ou F12 |
| Pix vous accueille | **Appuyez sur Enter.** C'est le dernier moment pour annuler : éteignez si vous hésitez |
| Installation, avec une barre de progression | Rien |
| « C'est prêt ! », puis l'ordinateur s'éteint | Retirez la clé et rallumez |

Si l'ordinateur a plusieurs disques internes, Pix demande lequel effacer. Il ne devine pas, pour ne pas effacer vos photos par erreur. Les disques USB ne sont jamais proposés.

### Garder Windows à côté

Pixel OS s'installe alors dans une place vide du disque et ne touche à aucune partition de Windows. Au démarrage, un menu propose Pixel OS ou Windows. Il faut un PC récent (UEFI, presque tous depuis 2012).

**D'abord, dans Windows :**

1. **Copiez vos fichiers importants ailleurs**, sur un disque externe par exemple.
2. **Notez la clé de récupération BitLocker** si votre disque est chiffré, ce qui est fréquent avec Windows 11 : elle se trouve sur [account.microsoft.com/devices/recoverykey](https://account.microsoft.com/devices/recoverykey). Windows peut la demander après l'installation.
3. **Faites de la place** : clic droit sur le bouton Démarrer, « Gestion des disques », clic droit sur `C:`, « Réduire le volume ». Entrez `60000` pour libérer environ 60 Go. Il en faut 25 au minimum.
4. **Laissez cette place « Non allouée »** : n'y créez pas de volume.
5. **Éteignez complètement** : maintenez Maj en cliquant sur « Arrêter ».

**Ensuite, avec la clé :** Pix écrit « 1 = garder Windows » et la place trouvée. **Tapez 1, puis Enter.** S'il ne propose pas ce choix, éteignez l'ordinateur : rien n'a été modifié. Vérifiez la place libre, puis recommencez.

<img src="choix.png" width="600" alt="Menu de démarrage : Pix, puis les choix Pixel OS, Options avancées et Windows">

Au démarrage, choisissez avec les flèches, puis Enter. Sans choix, Pixel OS démarre après 10 secondes.

Si le PC démarre toujours Windows sans montrer le menu, choisissez `debian` avec la touche de démarrage du PC, souvent F9, F11 ou F12.

## 2. Premier démarrage

Pix vous salue, puis le bureau s'ouvre directement. Aucun compte à créer.

| | |
|---|---|
| Identifiant | `pixel` |
| Mot de passe | `pixel` |
| Langue et clavier | Français de Belgique, clavier belge |
| Réseau par câble | Automatique |
| Wi-Fi | Cliquez sur l'icône réseau, près de l'heure, et choisissez votre Wi-Fi |

> **Changez le mot de passe.** Tout le monde peut lire celui-ci sur cette page. Pix vous le propose à la première ouverture. Plus tard : « Premiers réglages », puis « Mot de passe ».

La session s'ouvre sans demander de mot de passe. C'est pratique à la maison, moins sur un portable qui voyage.

## 3. Ce que Pixel OS contient

La clé contient le résultat de ces sept étapes. Sur une Debian 13 déjà installée, `sudo ./installer.sh` les refait par Internet. Chacune peut aussi se lancer seule, par exemple `sudo ./plume/installer.sh`.

### Système (`systeme/`)

- VLC et les codecs (MP3, vidéo), les pilotes Wi-Fi, son et vidéo, et les correctifs des processeurs Intel et AMD.
- Les mises à jour automatiques chaque jour, depuis le serveur Debian le plus proche, sans jamais imposer de redémarrage. Celles du cœur du système servent au prochain allumage.
- La mémoire compressée, l'entretien des disques SSD et des journaux limités à 200 Mo.
- Le pilote NVIDIA officiel, **seulement** avec `sudo ./installer.sh`, si Debian le recommande pour la carte et si Secure Boot est inactif. La clé garde le pilote libre.

- Un démarrage allégé : seuls les pilotes de la carte graphique du PC sont chargés à l'allumage. Les autres restent sur le disque.
- Trois modes d'énergie, selon ce que l'ordinateur accepte : Économie, Normal et Rapide.

### Logiciels (`logiciels/`)

- La sauvegarde des documents (Déjà Dup) et le retour en arrière du système (Timeshift). Rien n'est sauvegardé tant que vous ne les avez pas réglés.
- Le lien avec le téléphone (KDE Connect), l'aide à la vue et la création de clés USB.
- « Ajouter des logiciels », une liste à cocher qui installe tout d'un coup.

### Bureau (`bureau/`)

- Internet (Brave), courriel, tableur et présentations (LibreOffice), photos, musique, vidéos, appareil photo, scanner, imprimantes, Bluetooth et captures d'écran.
- La Logithèque, avec les applications de Debian et de Flathub (Flatpak), mises à jour toutes seules.
- Trois apparences (Pixel OS, façon Windows 10, façon Mac) en clair ou en sombre, et vingt et un fonds d'écran : Réglages, puis « Apparence », « Clair ou sombre » ou « Fonds d'écran ».
- Un menu réduit à l'essentiel. Terminal, dessin, archives, lecteur PDF et réglages techniques reviennent avec Réglages, « Outils avancés ».
- Les couleurs, les polices et les icônes de Pixel OS, sans modifier les fichiers des paquets Debian.

### Accueil (`bienvenue/`)

- À la première ouverture, Pix explique les réglages et laisse choisir : mot de passe, Internet, apparence, aides à la vue, énergie, outils et logiciels.
- Il n'envoie rien. Les choix restent dans le dossier personnel.

### Plume (`plume/`)

- Plume, vérifié avant d'être installé. S'il est abîmé, l'installation s'arrête.
- Il ouvre d'office les documents Word, OpenDocument, RTF, texte et PDF.
- Il fonctionne sans Internet et sans compte. LibreOffice Writer n'est pas installé : Plume le remplace.
- Le détail est dans le [README](../README.md#comment-plume-est-intégré).

### Aide (`infos/`)

- La page « Aide et contact » : coordonnées, mot de passe, vie privée et mentions légales.

### Démarrage (`plymouth/`)

- L'écran où Pix salue.

## Si l'installation s'arrête

| Message | Que faire |
|---|---|
| « Installation arrêtée (aucun disque interne trouvé) » | Pixel OS demande un disque interne d'au moins 15 Go |
| « Installation arrêtée (…) » | Notez les mots entre parenthèses, éteignez et recommencez. Si cela se répète, appelez Pixel's |
| « Pixel OS demande Debian 13 en 64 bits » (sans la clé) | Rien n'a été modifié. Utilisez la clé |
| « Arrêt pendant … » (sans la clé) | Vérifiez Internet, puis relancez `sudo ./installer.sh` |

## Revenir en arrière

`sudo sh /opt/pixel-os/installer.sh --retirer` défait les sept étapes. L'habillage et les réglages partent et Plume est désinstallé, mais vos documents et les autres logiciels restent.
