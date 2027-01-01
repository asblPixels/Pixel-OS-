[Documentation de Pixel OS](../README.md) › **Installer définitivement**

# Installer définitivement

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Étape 1 : sauvegardez vos données](#étape-1--sauvegardez-vos-données)
- [Étape 2 : vérifiez votre sauvegarde](#étape-2--vérifiez-votre-sauvegarde)
- [Étape 3 : installez](#étape-3--installez)
  - [Remplacer tout le contenu](#remplacer-tout-le-contenu)
  - [Garder Windows à côté](#garder-windows-à-côté)
  - [Sans clé USB, avec Pixel Duo](#sans-clé-usb-avec-pixel-duo)
  - [Et le chiffrement ?](#et-le-chiffrement-)
- [Étape 4 : personnalisez votre compte](#étape-4--personnalisez-votre-compte)
- [Étape 5 : Internet et mises à jour](#étape-5--internet-et-mises-à-jour)
- [Revenir en arrière](#revenir-en-arrière)

Ce chapitre met Pixel OS sur votre ordinateur, à la place de Windows ou à côté. Vous avez déjà [préparé la clé USB](essayer.md#préparer-la-clé-usb), et si possible [essayé Pixel OS](essayer.md). Pas de clé ? Voyez [Pixel Duo](#sans-clé-usb-avec-pixel-duo).

> [!CAUTION]
> **L'installation efface tout le contenu de l'ordinateur**, sauf si vous [gardez Windows ou l'autre système](#garder-windows-à-côté). C'est définitif.

## Étape 1 : sauvegardez vos données

Copiez tout ce que vous voulez garder sur un disque externe ou une autre clé USB, **pas sur celle de Pixel OS**. Pensez à :

- vos documents, photos, musiques et vidéos, y compris ceux du Bureau et des Téléchargements ;
- vos favoris et vos mots de passe enregistrés dans le navigateur ;
- vos courriels, s'ils sont dans un logiciel et pas seulement sur Internet ;
- les clés de vos logiciels payants.

## Étape 2 : vérifiez votre sauvegarde

Ouvrez plusieurs fichiers **depuis le disque de sauvegarde**, si possible sur un autre ordinateur. Débranchez ensuite ce disque avant d'installer.

> [!WARNING]
> Relisez l'étape 1. Une fois l'ordinateur effacé, nous ne pouvons pas garantir de retrouver vos fichiers.

## Étape 3 : installez

Il faut un disque interne d'au moins 15 Go. Sur un portable, branchez le secteur. Internet n'est pas nécessaire.

### Remplacer tout le contenu

[Démarrez sur la clé](essayer.md#démarrer-sur-la-clé), laissez « Installer Pixel OS » et appuyez sur **Enter**. C'est tout.

<img src="installation.png" width="800" alt="Trois temps de l'installation : Pix invite à appuyer sur Enter, la barre de progression avance, puis « C'est prêt ! Retirez la clé »">

| Ce que vous voyez | Ce que vous faites |
|---|---|
| Le menu avec Pix | **Appuyez sur Enter.** C'est le dernier moment pour changer d'avis : éteignez si vous hésitez |
| Une barre de progression | Rien |
| « C'est prêt ! », puis l'ordinateur s'éteint | Retirez la clé et rallumez |

Pix ne pose une question que dans deux cas : si le disque contient déjà quelque chose (Windows, Ubuntu, un autre système, des documents), ou s'il y a plusieurs disques internes. Il ne devine pas, pour ne pas effacer vos photos par erreur. Les disques USB ne sont jamais proposés.

L'installation s'arrête en route ? Voyez le [dépannage](depannage.md#si-linstallation-sarrête).

### Garder Windows à côté

Pixel OS s'installe alors dans une place vide du disque et ne touche à aucune partition de Windows. Au démarrage, un menu propose Pixel OS ou Windows. Il faut un PC récent (UEFI, presque tous depuis 2012).

**D'abord, dans Windows :**

1. **Copiez vos fichiers importants ailleurs**, sur un disque externe par exemple.
2. **Notez la clé de récupération BitLocker** si votre disque est chiffré, ce qui est fréquent avec Windows 11 : elle se trouve sur [account.microsoft.com/devices/recoverykey](https://account.microsoft.com/devices/recoverykey). Windows peut la demander après l'installation.
3. **Faites de la place** : clic droit sur le bouton Démarrer, « Gestion des disques », clic droit sur `C:`, « Réduire le volume ». Entrez `60000` pour libérer environ 60 Go. Il en faut 25 au minimum.
4. **Laissez cette place « Non allouée »** : n'y créez pas de volume.
5. **Éteignez complètement** : maintenez Maj en cliquant sur « Arrêter ».

**Ensuite, avec la clé :** Pix écrit « 1 = garder Windows » et la place trouvée. **Tapez 1, puis Enter.** Avec Ubuntu ou un autre système, il écrit « 1 = garder l'autre système ». S'il ne propose pas ce choix, éteignez l'ordinateur : rien n'a été modifié. Vérifiez la place libre, puis recommencez.

<img src="choix.png" width="600" alt="Menu de démarrage : Pix, puis les choix Pixel OS, Options avancées et Windows">

Au démarrage, choisissez avec les flèches, puis Enter. Sans choix, Pixel OS démarre après 10 secondes.

Le menu montre aussi les autres systèmes des disques internes : un second Windows, Ubuntu, Fedora… Pixel OS les cherche à l'installation, puis chaque jour. Il ne fait que les lire.

Si le PC démarre toujours Windows sans montrer le menu, choisissez `debian` avec la touche de démarrage du PC, souvent F9, F11 ou F12.

### Sans clé USB, avec Pixel Duo

Pixel Duo installe Pixel OS à côté de Windows, depuis Windows. Il ne sait pas remplacer Windows : pour cela, il faut une clé.

> [!IMPORTANT]
> Utilisez la version 0.1.1 ou une plus récente : la 0.1.0 s'arrêtait sur l'écran `grub>` au redémarrage. Faites d'abord les étapes 1 et 2.

1. **Notez la clé de récupération BitLocker** si votre disque est chiffré : [account.microsoft.com/devices/recoverykey](https://account.microsoft.com/devices/recoverykey).
2. **Téléchargez et ouvrez** [Pixel-Duo.exe](https://github.com/asblPixels/Pixel-OS-/raw/main/pixel-duo/Pixel-Duo.exe). Windows peut avertir, car le fichier n'est pas signé : « Informations complémentaires », puis « Exécuter quand même ».
3. **Choisissez la taille** en glissant la barre : 30 Go au minimum. Cliquez sur « Installer », puis « Démarrer ».
4. **Redémarrez** quand il vous le propose. Le menu de Pix lance l'installation après 10 secondes. N'éteignez pas l'ordinateur.
5. **Choisissez Pixel OS ou Windows** dans le menu qui s'affiche ensuite à chaque démarrage.
6. **De retour dans Windows, rouvrez Pixel Duo** : il retire l'installateur, qui ne sert plus.

| Vous voulez | Faites ceci |
|---|---|
| Seulement regarder | Dans le menu de Pix, descendez sur « Essayer sans installer » |
| Changer d'avis avant l'installation | Dans Pixel Duo, « Tout annuler » |
| Comprendre un refus | Pixel Duo dit pourquoi, et rien n'est modifié. Sur un PC ancien, prenez une clé |

### Et le chiffrement ?

Sans chiffrement, celui qui vole l'ordinateur peut lire vos fichiers. Pour un portable qui voyage, choisissez **« Installer et chiffrer »** dans le menu de la clé.

Pix vous demande un mot de passe de 8 signes au moins, deux fois. Il faudra ensuite le taper à chaque allumage.

> [!CAUTION]
> **Notez ce mot de passe et gardez-le chez vous, loin de l'ordinateur.** S'il est perdu, vos documents le sont aussi : personne ne peut les récupérer, pas même nous. Gardez toujours une sauvegarde ailleurs.

Le choix se fait à l'installation seulement. Ce mot de passe n'est pas celui de votre session, et changer l'un ne change pas l'autre.

## Étape 4 : personnalisez votre compte

Pix vous salue, puis le bureau s'ouvre directement. Le compte existe déjà :

| | |
|---|---|
| Identifiant | `pixel` |
| Mot de passe | `pixel` |
| Langue et clavier | Français de Belgique, clavier belge |

> [!IMPORTANT]
> **Changez le mot de passe.** Tout le monde peut lire celui-ci sur cette page. Pix vous le propose à la première ouverture. Plus tard : « Premiers réglages », puis « Mot de passe ».

Pix présente ensuite Internet, l'apparence, le confort, l'énergie, les outils et les logiciels. Rien n'est obligatoire, et l'on va d'une étape à l'autre dans l'ordre que l'on veut.

La session s'ouvre sans demander de mot de passe. C'est pratique à la maison, moins sur un portable qui voyage.

## Étape 5 : Internet et mises à jour

[Connectez-vous](essayer.md#se-connecter-à-internet), par câble ou en Wi-Fi. **Les mises à jour se font ensuite seules, chaque jour**, sans redémarrage imposé. Vous n'avez rien à lancer.

La première fois, laissez l'ordinateur allumé un moment : il rattrape tout ce qui a changé depuis la fabrication de la clé.

**C'est fini, bienvenue chez vous !**

## Revenir en arrière

`sudo sh /opt/pixel-os/installer.sh --retirer` enlève l'habillage, les réglages et Plume. Il reste une Debian, avec vos documents et les autres logiciels. Pour retrouver Windows après l'avoir effacé, il faut le réinstaller avec sa propre clé USB.

---

**← [Essayer Pixel OS](essayer.md)  |  [Pixel OS au quotidien](utiliser.md) →**

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/installation.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
