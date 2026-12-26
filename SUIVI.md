# Suivi de Pixel OS

État au **26 décembre 2026**, préparation de la 0.9.5. À lire en premier, à tenir à jour avec chaque travail ([consignes](CLAUDE.md)).

## Où en est-on

| | |
|---|---|
| Dernière version | **0.9.4**, publiée |
| Dernière clé prête | 0.9.4, contrôlée |
| Depuis | `belgique/` (eID, signature, favoris), par `mise-a-jour.sh`  ; d'office dans la clé 0.9.5, à publier |
| Prochaine étape | Essai sur un vrai PC, avec Windows à garder |
| Objectif | 1.0, une fois les vrais PC vérifiés |

## À faire

1. ⏳ Essayer un vrai lecteur et une vraie carte d'identité : lecture, connexion CSAM, signature sur esign.belgium.be.
2. ⏳ Essayer sur le PC Windows du président : « Essayer » d'abord, puis « 1 = garder Windows ».
3. Corriger ce que cet essai révèle, puis publier la 1.0.
4. Rendre automatiques les mises à jour de Plume et de l'habillage de Pixel OS.

En attente de sa décision : garder ou non Orca, Magnus et Onboard installés d'office ; nettoyage de l'historique du dépôt.

## Essais

✅ fait · ⚠️ partiel · ❌ jamais fait. Tous sur PC virtuels.

| Essai | Résultat | Version | À refaire si |
|---|---|---|---|
| Installation sur disque vide, BIOS et UEFI | ✅ jusqu'au bureau | 0.9.3 | `cle-usb/installe`, `cle-usb/fabriquer.sh` |
| Installation avec Secure Boot | ✅ jusqu'au bureau | 0.9.3 | idem |
| À côté d'un Windows simulé | ✅ ses partitions restent identiques, les deux systèmes démarrent | 0.9.3 | `cle-usb/installe` |
| Windows sans place libre | ✅ Enter et 1 n'effacent rien | 0.9.3 | `cle-usb/installe` |
| Chiffres belges, avec et sans Maj | ✅ | 0.9.3 | `cle-usb/installe` |
| Essayer sans installer, BIOS et Secure Boot | ✅ bureau ouvert, 0 écriture, même après un arrêt brutal | 0.9.4, image d'essai | `cle-usb/fabriquer.sh` |
| Menu de la clé, BIOS, UEFI et Secure Boot | ✅ | 0.9.4, image d'essai | `cle-usb/fabriquer.sh`, `cle-usb/menu.png` |
| Clé renommée | ⚠️ « Installer » démarre, « Essayer » non : écrit dans le dépannage | 0.9.4, image d'essai | `cle-usb/fabriquer.sh` |
| Clavier, souris, accueil, terminal, Brave, Plume | ✅ | 0.9.2 | `bureau/`, `bienvenue/`, `plume/` |
| Wi-Fi | ⚠️ simulé seulement | 0.9.2 | `bureau/installer.sh` |
| Imprimantes | ⚠️ liste des modèles seulement | 0.9.2 | `bureau/installer.sh` |
| Clé 0.9.4 publiée | ✅ empreinte, menu, essai jusqu'au bureau, 0 écriture | 0.9.4 | jamais |
| `mise-a-jour.sh` sur une 0.9.4 | ✅ compte neuf, compte avec favoris, relance, retrait | après 0.9.4 | `belgique/`, `mise-a-jour.sh` |
| Extension de signature | ✅ s'installe seule, parle au module 2.12, « aucun lecteur » | après 0.9.4 | `belgique/` |
| `belgique/` dans une clé fabriquée | ⚠️ fabrication réussie, 2,05 Go ; pas encore démarrée | 0.9.5 | `cle-usb/`, `belgique/` |
| Liens de la documentation | ✅ `essais/liens.py` | 0.9.4 | toute page `.md` |
| Vrai PC, vrai Windows, BitLocker | ❌ | | |
| Windows lancé depuis le menu avec Secure Boot | ❌ | | |
| Son, veille, batterie, luminosité, webcam, scanner, téléphone | ❌ | | |
| Pilote NVIDIA officiel, dictée de Plume | ❌ | | |

## Refaire un essai

```sh
essais/vm.sh /tmp/pc secure cle pixel-os.iso   # bios, uefi ou secure ; cle ou disque
essais/vm.py /tmp/pc photo ecran.png           # voir l'écran
essais/vm.py /tmp/pc touche down ret           # choisir « Essayer »
essais/vm.py /tmp/pc ecritures                 # doit rester à 0 pendant l'essai
essais/vm.py /tmp/pc quitter
```

Sans accélération matérielle, compter 25 s pour le menu et 4 minutes pour le bureau. Pour changer seulement le menu ou `installe`, `xorriso -map` sur une image existante évite de tout refabriquer.

## Décisions prises

- Debian 13 et LXQt. Plume obligatoire. Pix salue au démarrage.
- « Installer » reste le premier choix de la clé : un seul Enter suffit.
- Aucune question à l'installation, sauf si Windows est là ou s'il y a plusieurs disques. Le numéro 1 n'efface jamais un Windows.
- Français, clavier belge, compte `pixel`, session ouverte d'office.
- Ne pas écrire que les programmes Windows tournent grâce à Flatpak : c'est faux. Dire que beaucoup d'applications connues existent aussi sur Flathub (présence contrôlée le 26 décembre 2026).
- Belgique : logiciels officiels de l'État seulement, favoris aux adresses exactes, contrôlées une par une.  La liste de l'accueil doit suivre `belgique/favoris.txt` : `essais/liens.py` le vérifie.
- Mises à jour automatiques, jamais de redémarrage imposé.
- Documentation sur le modèle du guide Fedora, avec nos propres phrases. Crédits et licences sur l'accueil.

## Pièges connus

- **Favoris non contrôlables d'ici** : wallonie.be ne répond pas à nos serveurs, et SNCB, TEC et mc.be bloquent les robots. Leur adresse est à ouvrir une fois sur un vrai PC.
- **sign.belgium.be n'a pas de page d'accueil** : le service pour les citoyens est esign.belgium.be.
- **`xserver-xorg-input-libinput` doit rester installé** : sans lui, ni clavier ni souris.
- **Secure Boot** : GRUB n'accepte que sa police intégrée (`loadfont unicode`).
- **`sfdisk -F` ignore l'option `-o`** : la place libre se calcule avec le début et la fin.
- **L'image doit rester sous 2 Gio**, limite de GitHub.
- **Les versions se publient à la main** : les sessions Claude ne peuvent ni créer de version, ni changer la description ou les mots-clés du dépôt. Préparer un lien prérempli `releases/new?tag=…`.
- **Pendant environ 20 minutes après une publication**, le lien de téléchargement ne marche pas : GitHub fabrique la clé.
- **Écrire la clé avec balenaEtcher** : hop la refuse.
