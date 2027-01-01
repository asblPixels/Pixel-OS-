[Documentation de Pixel OS](../README.md) › **Dépannage**

# Dépannage

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [La clé USB](#la-clé-usb)
- [Si l'installation s'arrête](#si-linstallation-sarrête)
- [Windows à côté](#windows-à-côté)
- [Écran grub après Pixel Duo](#écran-grub-après-pixel-duo)
- [Au quotidien](#au-quotidien)
- [Carte d'identité et signature](#carte-didentité-et-signature)
- [Avant de nous contacter](#avant-de-nous-contacter)

Trouvez votre situation, puis suivez la solution. Rien ne marche ? [Appelez Pixel's](../README.md#aide-et-contact).

## La clé USB

| Problème | Solution |
|---|---|
| L'outil refuse `pixel-os.iso` | Utilisez [balenaEtcher](https://etcher.balena.io). Pour installer sans clé, prenez [Pixel Duo](installation.md#sans-clé-usb-avec-pixel-duo) et non hop, qui ne connaît pas Pixel OS |
| Windows veut formater la clé | Cliquez sur **Annuler**. Il ne sait pas la lire, c'est normal |
| Le PC démarre Windows au lieu de la clé | Rallumez en appuyant sur la touche de choix du démarrage, souvent F9, F11 ou F12. Ou, dans Windows : Maj + Redémarrer, puis « Utiliser un périphérique » |
| « Essayer » s'arrête sur `(initramfs)` | La clé a été renommée. Écrivez-la à nouveau avec balenaEtcher, sans changer son nom |
| La clé ne démarre pas du tout | [Vérifiez le téléchargement](essayer.md#préparer-la-clé-usb), puis écrivez-la à nouveau |

## Si l'installation s'arrête

| Message | Que faire |
|---|---|
| « Installation arrêtée (aucun disque interne trouvé) » | Pixel OS demande un disque interne d'au moins 15 Go |
| « Installation arrêtée (…) » | Notez les mots entre parenthèses, éteignez et recommencez. Si cela se répète, appelez Pixel's |
| « Pixel OS demande Debian 13 en 64 bits » (sans la clé) | Rien n'a été modifié. Utilisez la clé |
| « Arrêt pendant … » (sans la clé) | Vérifiez Internet, puis relancez `sudo ./installer.sh` |

## Windows à côté

| Problème | Solution |
|---|---|
| Pix ne propose pas « 1 = garder Windows » | Éteignez : rien n'a été modifié. Il faut un PC UEFI et 25 Go « Non alloués ». [Refaites la préparation](installation.md#garder-windows-à-côté) |
| Windows demande une clé BitLocker | Elle se trouve sur [account.microsoft.com/devices/recoverykey](https://account.microsoft.com/devices/recoverykey) |
| Le PC démarre Windows sans montrer le menu | Choisissez `debian` avec la touche de démarrage du PC |
| Le PC démarre Pixel OS sans montrer le menu | Réglages, « Mises à jour », puis installez la 0.9.7 ou plus récente. Rallumez : les autres systèmes sont au menu |
| « no such device » en choisissant un système d'un autre disque | Éteignez « Fast Boot » dans le BIOS : il ne réveille qu'un disque |

## Écran grub après Pixel Duo

L'écran noir affiche `grub>` au lieu du menu de Pix ? C'était un défaut de Pixel Duo 0.1.0. Rien n'est installé, et Windows est intact.

1. Appuyez sur **Ctrl + Alt + Suppr**, ou éteignez puis rallumez : Windows revient.
2. Téléchargez [Pixel Duo 0.1.1](https://github.com/asblPixels/Pixel-OS-/raw/main/pixel-duo/Pixel-Duo.exe) ou plus récent, et ouvrez-le.
3. Cliquez sur **Réessayer** ou **Redémarrer** : il répare l'installateur déjà copié, sans retéléchargement.

## Au quotidien

**Commencez par « Réparer mon ordinateur »**, dans les applications. Pix vérifie Internet, le son, les imprimantes, les mises à jour et la place libre, montre ce qu'il trouve, et répare si vous cliquez. Il ne touche ni à vos documents, ni à vos logiciels.

| Problème | Solution |
|---|---|
| L'écran reste noir avec la souris, juste après le démarrage | Attendez un peu : le bureau se charge. C'est plus long la première fois |
| Pas de Wi-Fi | Cliquez sur l'icône réseau, près de l'heure. Si aucun réseau n'apparaît, branchez un câble et contactez-nous avec le modèle du PC |
| Un document Word s'ouvre mal | Ouvrez-le dans Plume. LibreOffice n'est prévu ici que pour les tableaux et les présentations |
| Une application garde l'ancien thème | Fermez-la, puis rouvrez-la |
| Le terminal ou un réglage manque | Réglages, puis « Outils avancés » |
| Une application Windows ne s'ouvre pas | Les fichiers `.exe` ne s'ouvrent pas directement. [Retrouvez l'application ou son équivalent](utiliser.md#retrouver-ses-applications-de-windows) |
| Mot de passe demandé | `pixel`, sauf si vous l'avez changé |

## Carte d'identité et signature

| Problème | Solution |
|---|---|
| « Aucun lecteur de cartes trouvé » | Rebranchez le lecteur, sur une autre prise USB si besoin. Le clavier-lecteur de la banque ne lit pas toujours l'eID |
| Le site ne propose pas la carte | Fermez toutes les fenêtres de Brave, insérez la carte, puis rouvrez Brave |
| Brave installé depuis la Logithèque (Flatpak) | Il ne voit pas la carte. Utilisez le Brave fourni avec Pixel OS |
| L'extension BeIDConnect manque | Elle arrive par Internet au premier lancement de Brave. Attendez une minute, puis relancez-le |

## Avant de nous contacter

Notez le modèle de l'ordinateur, ce que vous faisiez, et le message exact ou une photo de l'écran. Pour les techniciens, ces commandes aident beaucoup :

```sh
lspci -nnk            # matériel et pilotes utilisés
systemctl --failed    # services en échec
journalctl -b -p err  # erreurs depuis le démarrage
```

---

**← [Pixel OS au quotidien](utiliser.md)**

Envie d'aider ? [Corrigez cette page](https://github.com/asblPixels/Pixel-OS-/edit/main/docs/depannage.md), [signalez une erreur](contribuer.md#signaler-un-problème) ou voyez [comment contribuer](contribuer.md).
