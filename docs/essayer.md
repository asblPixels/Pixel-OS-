[Documentation de Pixel OS](../README.md) › **Essayer Pixel OS**

# Essayer Pixel OS

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Ce qu'il vous faut](#ce-quil-vous-faut)
- [Préparer la clé USB](#préparer-la-clé-usb)
- [Démarrer sur la clé](#démarrer-sur-la-clé)
- [Essayer sans installer](#essayer-sans-installer)
  - [Votre matériel fonctionne-t-il ?](#votre-matériel-fonctionne-t-il-)
- [Se connecter à Internet](#se-connecter-à-internet)
- [Et maintenant ?](#et-maintenant-)

Vous pouvez essayer Pixel OS **sans rien installer**. Il démarre depuis une clé USB, et votre système actuel reste comme il est.

Pour essayer, il vous faut :

- télécharger Pixel OS ;
- préparer une clé USB ;
- démarrer dessus et choisir « Essayer sans installer ».

S'il vous plaît, vous pourrez ensuite :

- sauvegarder vos données ;
- vérifier cette sauvegarde ;
- [l'installer définitivement](installation.md).

> [!NOTE]
> « Essayer sans installer » arrive avec la **version 0.9.4**. La clé 0.9.3 et les précédentes ne savent qu'installer.

## Ce qu'il vous faut

| | |
|---|---|
| Processeur | Intel ou AMD, 64 bits |
| Mémoire | 3 Go pour nos essais ; nous n'avons pas essayé avec moins |
| Clé USB | 4 Go ou plus |
| Internet | Pour télécharger l'image |

## Préparer la clé USB

> [!WARNING]
> Tout le contenu de la clé USB sera effacé.

**Sous Debian ou Pixel OS, avec Pixel Duo :**

1. **Téléchargez et ouvrez** [Pixel-Duo.deb](https://github.com/asblPixels/Pixel-OS-/raw/main/pixel-duo/debian/Pixel-Duo.deb), puis « Installer ».
2. **Branchez la clé** et ouvrez Pixel Duo dans le menu des applications.
3. **Cliquez** sur « Créer la clé », puis sur « Effacer et créer ». Pixel Duo télécharge Pixel OS, écrit la clé, la relit en entier et l'éjecte.

<img src="pixel-duo-debian.png" width="600" alt="Pixel Duo sous Debian : la clé USB branchée est choisie, avec le bouton Créer la clé">

**Sous Windows ou Mac, avec balenaEtcher :**

1. **Téléchargez** [pixel-os.iso](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso). Ne l'ouvrez pas et ne copiez pas le fichier sur la clé : cela ne suffit pas.
2. **Installez** [balenaEtcher](https://etcher.balena.io), un logiciel gratuit.
3. **Écrivez la clé** : « Flash from file » et choisissez `pixel-os.iso`, « Select target » et choisissez la clé, puis « Flash ». Etcher vérifie la copie à la fin.
4. **Windows propose de formater la clé ? Cliquez sur Annuler.** Il ne sait pas la lire, c'est normal.

Pour vérifier le téléchargement, dans PowerShell : `Get-FileHash pixel-os.iso`. Le résultat doit être le même que dans [pixel-os.iso.sha256](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso.sha256).

## Démarrer sur la clé

**Depuis Windows 10 ou 11 :** maintenez **Maj** en cliquant sur Redémarrer, puis « Utiliser un périphérique » et choisissez la clé.

**Depuis un ordinateur éteint :** branchez la clé, allumez, et appuyez aussitôt et plusieurs fois sur la touche de choix du démarrage. Elle dépend de la marque. Les plus fréquentes sont **F12**, **F11**, **F9**, **F10**, **F2**, **Échap** et **Suppr**. Elle est souvent écrite sur le premier écran.

Pix s'affiche avec trois choix :

<img src="menu-cle.png" width="600" alt="Menu de la clé USB : Pix salue, avec les choix Installer Pixel OS, Essayer sans installer, et Installer et chiffrer">

> [!WARNING]
> **« Installer Pixel OS » est choisi d'avance.** Pour essayer, descendez d'une ligne avec la flèche **↓**, puis appuyez sur Enter.

## Essayer sans installer

Le bureau s'ouvre tout seul, sans mot de passe à taper. Pix peut vous proposer les premiers réglages : cliquez sur « Plus tard » pour aller droit au but.

Promenez-vous : ouvrez les applications avec la touche Windows, écrivez dans Plume, changez l'apparence. Tout fonctionne comme après une installation, à trois différences près :

- **C'est plus lent**, car tout est lu sur la clé.
- **Rien n'est gardé.** Vos réglages et vos fichiers disparaissent à l'extinction, sauf si vous les copiez sur un autre disque.
- **Rien n'est modifié** sur l'ordinateur, tant que vous n'ouvrez pas vous-même un de ses disques pour y changer des fichiers.

### Votre matériel fonctionne-t-il ?

C'est le vrai intérêt de l'essai. Vérifiez :

- [ ] le Wi-Fi ;
- [ ] le son, avec une vidéo sur Internet ;
- [ ] la luminosité de l'écran, sur un portable ;
- [ ] la webcam, avec « Appareil photo » ;
- [ ] l'imprimante et le scanner ;
- [ ] les [aides à la vue](utiliser.md#mieux-voir-et-mieux-lire), si vous en avez besoin.

Quelque chose ne va pas ? [Dites-le-nous](contribuer.md#signaler-un-problème) avec le modèle de l'ordinateur, même si vous n'installez pas.

## Se connecter à Internet

**Par câble**, branchez-le : c'est automatique. **En Wi-Fi**, cliquez sur l'icône réseau, près de l'heure, choisissez votre réseau et tapez son mot de passe.

## Et maintenant ?

**Vous avez fini ?** Éteignez avec le bouton en haut à droite, puis retirez la clé. Votre ancien système revient au prochain démarrage.

**Vous êtes conquis ?** Passez à [l'installation définitive](installation.md).

---

**← [Introduction](../README.md)  |  [Installer définitivement](installation.md) →**

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/essayer.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
