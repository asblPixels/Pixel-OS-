[Documentation de Pixel OS](../README.md) › **Installer**

# Installer Pixel OS

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Avant de commencer](#avant-de-commencer)
- [1. Avec la clé USB](#1-avec-la-clé-usb)
- [2. Premier démarrage](#2-premier-démarrage)
- [Revenir en arrière](#revenir-en-arrière)

Ce chapitre vous mène d'un PC sous Windows à un PC sous Pixel OS. Il y a trois temps : préparer une clé USB, démarrer dessus, puis attendre.

L'installation elle-même demande un seul geste : appuyer sur Enter. Pix fait le reste, sans Internet. Il ne pose une question que si Windows est là ou s'il y a plusieurs disques.

> **L'installation efface tout le contenu de l'ordinateur**, sauf si vous [gardez Windows](#garder-windows-à-côté). Dans les deux cas, sauvegardez d'abord vos fichiers. Sur un portable, branchez le secteur.

## Avant de commencer

| | |
|---|---|
| Processeur | Intel ou AMD, 64 bits |
| Mémoire | 3 Go pour nos essais ; nous n'avons pas essayé avec moins |
| Disque | 15 Go au minimum, ou 25 Go libres à côté de Windows |
| Clé USB | 4 Go ou plus |
| Internet | Pour télécharger l'image, pas pour l'installer |

| Votre situation | Allez à |
|---|---|
| Remplacer tout ce qu'il y a sur le PC | [Préparer la clé](#préparer-la-clé-sous-windows), puis [Installer](#installer) |
| Garder Windows | [Garder Windows à côté](#garder-windows-à-côté) d'abord, puis la clé |
| Une Debian 13 est déjà installée | [Guide technique](technique.md#installer-sur-une-debian-13-déjà-installée) |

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

Il s'arrête en route ? Voyez le [dépannage](depannage.md#si-linstallation-sarrête).

## Revenir en arrière

`sudo sh /opt/pixel-os/installer.sh --retirer` défait les sept étapes. L'habillage et les réglages partent et Plume est désinstallé, mais vos documents et les autres logiciels restent.

---

**← [Découvrir le bureau](decouvrir.md)  |  [Utiliser Pixel OS](utiliser.md) →**

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/installation.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
