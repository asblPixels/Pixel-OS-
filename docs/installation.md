# L'installation, étape par étape

> Guide en cours d'écriture : la clé est encore en test et les captures seront ajoutées après l'essai complet.

Ce que vous voyez, ce que vous faites, et ce que Pixel OS change à chaque étape. Le [README](../README.md#installer) explique comment fabriquer la clé USB.

> **L'installation efface tout le disque choisi.** Sauvegardez d'abord vos fichiers. Branchez le secteur sur un portable, et de préférence un câble réseau : Internet est nécessaire du début à la fin.

## 1. Avec la clé USB

| Étape | Ce que vous faites |
|---|---|
| Menu de la clé | Appuyez sur Enter |
| Recherche de la clé, chargement des composants | Rien |
| Réseau | Rien avec un câble. Sinon, choisissez votre Wi-Fi et tapez son mot de passe |
| Nom et mot de passe | Choisissez-les : ils serviront à ouvrir votre session |
| Disque | Choisissez-le s'il y en a plusieurs, puis confirmez l'effacement. **C'est le dernier moment pour annuler** |
| Système de base, logiciels, programme de démarrage | Rien |
| Pixel OS, en cinq étapes | Rien. C'est la partie la plus longue |
| Fin | Retirez la clé et redémarrez |

## 2. Ce que Pixel OS installe

La clé lance ces cinq étapes toute seule, dans cet ordre. Sur une Debian 13 déjà installée, `sudo ./installer.sh` fait exactement la même chose. Chaque étape peut aussi se lancer seule, par exemple `sudo ./plume/installer.sh`.

### Système (`systeme/`)

- Ajoute les sources Debian des pilotes de fabricants, puis met tout le système à jour.
- Installe VLC et les codecs (MP3, vidéo), les pilotes Wi-Fi, son et vidéo, et les correctifs des processeurs Intel et AMD.
- Installe le pilote NVIDIA officiel **seulement** si Debian le recommande pour la carte et si Secure Boot est inactif. Sinon, le pilote libre reste en place.
- Active les mises à jour automatiques chaque jour, sans jamais imposer de redémarrage.
- Active la mémoire compressée et l'entretien des disques SSD, et limite les journaux à 200 Mo.

### Bureau (`bureau/`)

- Installe le bureau LXQt, l'écran de connexion et les logiciels de tous les jours : Firefox, Thunderbird, photos, calculatrice, imprimantes, logithèque.
- Règle le français de Belgique, le clavier belge et l'heure de Bruxelles.
- Pose les couleurs, les polices, les icônes et le menu de Pixel OS, sans modifier les fichiers des paquets Debian.
- Garde une copie des réglages de langue et de navigateur d'origine, pour pouvoir revenir en arrière.

### Plume (`plume/`)

- Télécharge Plume depuis sa page officielle et vérifie que le fichier est intact. S'il est abîmé, rien n'est installé.
- Ouvre d'office avec Plume les documents Word, OpenDocument, RTF, texte et PDF.
- Sans Internet, le fichier `.deb` de Plume peut être posé dans le dossier `plume/`. Les autres étapes, elles, demandent toujours Internet.

### Aide (`infos/`)

- Ajoute la page « Aide et à propos » au menu : coordonnées, vie privée et mentions légales.

### Démarrage (`plymouth/`)

- Installe l'écran où Pix salue, puis met à jour le programme de démarrage.

## 3. Premier démarrage

Pix vous salue pendant le démarrage, puis l'écran de connexion demande votre mot de passe et le bureau s'ouvre.

## Si l'installation s'arrête

| Message | Que faire |
|---|---|
| « Pixel OS demande Debian 13 en 64 bits » | Rien n'a été modifié. Installez d'abord Debian 13, ou utilisez la clé |
| « Arrêt pendant … » | Vérifiez Internet, puis relancez `sudo ./installer.sh` : les étapes déjà faites peuvent être refaites sans risque |
| « Fichier abîmé ou modifié : Plume n'est pas installé » | Relancez : le téléchargement était incomplet |

Depuis la clé, si la dernière étape échoue, Debian est déjà installée. Démarrez dessus, connectez-vous et lancez `sudo sh /opt/pixel-os/installer.sh`.

## Revenir en arrière

`sudo ./installer.sh --retirer` défait les étapes dans l'ordre inverse. L'habillage et les réglages partent et Plume est désinstallé, mais vos documents et les autres logiciels restent.
