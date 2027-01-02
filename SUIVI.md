# Suivi de Pixel OS

État au **2 janvier 2027**, version **1.0** publiée. Le détail des essais et des décisions ; pour reprendre, lire [REPRISE.md](REPRISE.md). À tenir à jour avec chaque travail ([consignes](CLAUDE.md)).

## Où en est-on

| | |
|---|---|
| Dernière version | **1.0**, publiée le 2 janvier 2027 |
| Dernière clé prête | 1.0, en ligne ; la même fabrication essayée sur huit PC virtuels (`essais/pc.sh`) |
| Prochaine étape | Voir la 1.0 sur de vrais PC : mise à jour, clé, clics et vitesse |
| Objectif | Petites mises à jour, sans réinstaller |

## À faire

1. ⏳ Essayer un vrai lecteur et une vraie carte d'identité : lecture, connexion CSAM, signature sur esign.belgium.be.
2. ⏳ Chronométrer sur trois vrais PC l'installation (3 min annoncées), les réglages (3 min) et le total avec mises à jour (moins de 10 min) : la page d'accueil l'affiche.
3. ⏳ Pixstyle (0.9.8.2) sur un vrai PC, avec et sans vraie carte graphique : flou, fluidité, sons, noms des icônes du bureau.
   Clics mal pris en compte : une cause trouvée et corrigée, le double-clic sur la barre. À confirmer sur le PC lent. Lenteurs : rien trouvé ici (menus ouverts en 30 à 220 ms, apparence changée en 2 s environ) ; il faut mesurer sur le PC concerné.
4. ⏳ Confirmer Pixel Duo 0.1.1 sur un vrai PC : réduction de Windows, redémarrage, installation, retrait de l'installateur.
5. Corriger ce que ces essais révèlent.
6. Ouvrir Brave pour la première fois sur un vrai PC et attendre une minute : sur PC virtuel sans accélération, il se ferme seul après 20 s la première fois, même sans nos favoris. Le même Brave tient hors émulation.

7. ⏳ Confirmer le menu de démarrage de la 0.9.7 sur le PC où il manquait : noter le PC et les systèmes vus au menu.
8. ⏳ Vérifier le nouveau message de mise à jour sur un vrai PC : un PC en 0.9.7 doit le montrer pour la 0.9.7.1.
9. ⏳ « Récupérer depuis Windows » sur un vrai disque Windows, avec OneDrive ; surtout, qu'un fichier resté en ligne soit sauté et non copié vide.

En attente de sa décision : activer les mises à jour signées ([trois gestes](docs/technique.md#mises-à-jour-signées)) ; garder ou non Orca, Magnus et Onboard installés d'office ; nettoyage de l'historique du dépôt.


## Mots de passe (prochaine mise à jour, méthode à valider)

- Aujourd'hui `pixel-os-windows` copie les dossiers et les favoris de Chrome, Edge, Brave et Firefox, jamais les mots de passe.
- Famille Firefox (Firefox, Floorp, Zen) : devrait être lisible depuis le disque Windows, avec le mot de passe principal s'il y en a un.
- Famille Chrome (Chrome, Edge, Brave, Opera) : chiffrés par la session Windows, illisibles depuis Pixel OS. Il faut l'export du navigateur, fait par la personne dans Windows, avant l'installation.
- Safari : export fait par la personne sur son Mac.
- Règles : accord de la personne, rien d'envoyé, rien dans les journaux, aucun mot de passe affiché, fichier d'export effacé après l'import, doublons écartés. Clés d'accès (passkeys) et codes à deux étapes : non repris, à dire clairement.
- Plume : « Traduire le document » demande LibreTranslate sur `127.0.0.1:5000`, absent de Pixel OS 1.0. Essayé avec le moteur installé à la main : ✅ français vers néerlandais.

## Essais

✅ fait · ⚠️ partiel · ❌ jamais fait. Tous sur PC virtuels, sauf mention contraire.

| Essai | Résultat | Version | À refaire si |
|---|---|---|---|
| Installation sur disque vide, BIOS, UEFI et 2 Go de mémoire | ✅ jusqu'au bureau, aucune panne au journal | 0.9.8 | `cle-usb/installe`, `cle-usb/fabriquer.sh` |
| Installation avec Secure Boot | ✅ jusqu'au bureau | 0.9.8 | idem |
| À côté d'un Windows ou d'un Ubuntu simulé | ✅ partitions identiques au bit près, Pixel OS démarre | 0.9.8 | `cle-usb/installe` |
| Windows ou Ubuntu sans place libre | ✅ 1 n'écrit rien (Ubuntu) ; Enter et 1 n'effacent rien (Windows, 0.9.3) | 0.9.8 | `cle-usb/installe` |
| Chiffres belges, avec et sans Maj | ✅ | 0.9.3 | `cle-usb/installe` |
| Essayer sans installer, BIOS et Secure Boot | ✅ bureau ouvert, 0 écriture, même après un arrêt brutal | 0.9.4, image d'essai | `cle-usb/fabriquer.sh` |
| Menu de la clé, BIOS, UEFI et Secure Boot | ✅ | 0.9.4, image d'essai | `cle-usb/fabriquer.sh`, `cle-usb/menu.png` |
| Clé renommée | ⚠️ « Installer » démarre, « Essayer » non : écrit dans le dépannage | 0.9.4, image d'essai | `cle-usb/fabriquer.sh` |
| Autres systèmes au menu (`pixel-os-demarrage`), UEFI | ✅ noyau Debian et vrai GRUB : Windows simulé sur une partition mal marquée, Ubuntu et Fedora simulés sur un 2e disque, chacun démarre ; Linux effacé et HOPINSTALL ignorés ; partitions voisines identiques au bit près. Sans Secure Boot | 0.9.7 | `maj/pixel-os-demarrage`, `maj/menu/` |
| Autres systèmes au menu, BIOS | ⚠️ réponses d'`os-prober` simulées, sans démarrage | 0.9.7 | idem |
| Clé 0.9.7 publiée | ✅ téléchargée par le lien public : empreinte, contenu identique au dépôt, menu, démarrage UEFI. « Essayer sans installer » pas refait | 0.9.7 | jamais |
| Installation complète avec la clé 0.9.7, disque vide, UEFI, faux Windows mal marqué sur un 2e disque | ✅ jusqu'à l'accueil de Pix ; Windows au menu, sans le lancer ; son disque reste identique au bit près. Sans Secure Boot | 0.9.7 | `cle-usb/installe`, `maj/pixel-os-demarrage` |
| Paquet `Pixel-OS-mise-a-jour.deb` publié | ✅ empreinte et contenu | 0.9.7 | jamais |
| Pose de la 0.9.7 sur un PC déjà installé ; clé 0.9.7 en BIOS ou avec Secure Boot | ❌ | 0.9.7 | `maj/`, `cle-usb/installe` |
| Étape « Pilotes » de Pix | ⚠️ choix vérifiés avec des cartes simulées ; `nvidia-driver` et `broadcom-sta-dkms` construits pour le noyau de Debian 13 ; jamais sur une vraie carte | 0.9.7 | `bienvenue/pixel-os-pilotes`, `bienvenue/pixel-os-bienvenue` |
| Clavier, souris, accueil, terminal, Brave, Plume | ✅ | 0.9.2 | `bureau/`, `bienvenue/`, `plume/` |
| Wi-Fi | ⚠️ simulé seulement | 0.9.2 | `bureau/installer.sh` |
| Imprimantes | ⚠️ liste des modèles seulement | 0.9.2 | `bureau/installer.sh` |
| Clé 0.9.5 publiée | ✅ empreinte, menu, essai jusqu'au bureau, 0 écriture | 0.9.5 | jamais |
| `mise-a-jour.sh` sur une 0.9.4 | ✅ compte neuf, compte avec favoris, relance, retrait | après 0.9.4 | `belgique/`, `mise-a-jour.sh` |
| 0.9.5 vers 0.9.6 par `Mettre-a-jour-Pixel-OS.desktop`, à la souris | ✅ favoris, redémarrage, bureau complet ; téléchargements simulés | avant 0.9.6 | `maj/`, `mise-a-jour.sh`, `bureau/installer.sh` |
| Bouton « Mettre à jour maintenant » de Pix | ⚠️ sans mot de passe, répond « à jour » ; nouvelle version pas essayée | avant 0.9.6 | `maj/`, `bienvenue/` |
| Un clic dans les Réglages, deux sur le bureau | ✅ | avant 0.9.6 | `bureau/installer.sh` |
| Gestes sans mot de passe | ✅ règles contrôlées avec `pkcheck` dans la session | avant 0.9.6 | `bureau/40-pixel-os.rules` |
| Fenêtre de mot de passe : polkit et `lxqt-sudo`, bon, faux, annulé, trois faux, huit formats | ⚠️ sur LXQt 2.1 d'Ubuntu, sans ouverture de session réelle ; à revoir sur un PC virtuel Debian | après 0.9.6 | `bureau/ecrans/mot_de_passe.py`, `bureau/lxqt-sudo` |
| Pose de la 0.9.6.1 sur le système de la clé 0.9.6 (`maj/prepare`, `--demarrage`) | ✅ sur le vrai système Debian, sans démarrage réel | 0.9.6.1 | `maj/`, `*/installer.sh` |
| Quatre apparences, tuiles, panneau rapide, couleurs, fenêtre « Mises à jour » | ⚠️ sur LXQt 2.1 d'Ubuntu ; Wi-Fi, son, luminosité et veille simulés | 0.9.6.1 | `bureau/` |
| Double-clic sur `Pixel-OS-mise-a-jour.deb` | ❌ rien ne s'ouvre sur une 0.9.6 : le fichier `.desktop` d'abord | 0.9.6 | `bureau/associations.txt` |
| Message de mise à jour : genre, contenu, trois boutons, rappel, fermeture | ⚠️ vrai `lxqt-notificationd` d'Ubuntu, fausse version, installation simulée | 0.9.7 | `bureau/ecrans/avis.py`, `bureau/ecrans/maj.py` |
| Icônes, trois familles : menus, dock, barre, tuiles, dossiers, corbeille | ✅ en session sur LXQt d'Ubuntu ; choix séparé de l'apparence, dossiers de couleur | 0.9.8.2 | `bureau/ecrans/familles.py`, `formes.py`, `icones.py` |
| Grille « Applications » complète, pages des Réglages, scripts, liens | ✅ `essais/controle.sh`, en quelques secondes, lancé par GitHub à chaque envoi | 0.9.8.2 | tout |
| Page « À propos » des Réglages : fiche du PC, numéro de série, aide | ⚠️ vue dans les quatre styles de Réglages, avec un matériel d'exemple ; textes vérifiés par `essais/infos.py`, sans lire les pilotes de la machine d'essai ; numéro de série essayé avec un faux service. Pas essayé : vrai PC | 0.9.8.3 | `bureau/ecrans/infos.py`, `reglages.py` |
| Clavier à l'écran (Onboard) à notre style | ✅ en session, touches belges : six apparences, clair, sombre, couleur, changement en direct, frappe. Pas essayé : écran tactile, Prisme | 0.9.8.3 | `bureau/clavier/`, `bureau/pixel-os` (`clavier`), `bureau/gnome.override` |
| Clé 1.0 (branche `essai-1.0`), huit PC virtuels | ✅ installée et démarrée partout : disque vide en BIOS et avec Secure Boot, chiffré, à côté de Windows et d'Ubuntu, 2 Go de mémoire. Bouton Pix et icônes vus sur le vrai Debian. Façon Windows 11, Givre, Obsidienne et Prisme pas encore vus là | 1.0 | `essais/pc.sh` |
| Saut direct vers la 1.0 depuis chaque version, anciennes versions effacées | ⚠️ le vrai `pixel-os-maj` des 19 versions 0.9.6 à 0.9.8.3, face à un faux GitHub qui n'a que la 1.0 : toutes la préparent, aucune ne demande une vieille version. Contenu des 25 étiquettes inclus dans la 1.0. Pas essayé : la pose au démarrage depuis chacune ; 0.9.1 à 0.9.5, qui passent par le fichier à télécharger | 1.0 | `maj/pixel-os-maj`, `maj/lanceur.sh` |
| Bouton Pix, barre flottante de Windows 11 et de Prisme, accueils fidèles aux maquettes | ⚠️ vus en session, sept apparences, 1366 × 768, clair et un passage en sombre, effets légers ; l'ancien fond Prisme est bien remplacé. Pas essayé : vrai PC, effets riches, Qt 6 de Debian | 0.9.8.3 | `bureau/apparences/`, `bureau/ecrans/scene.py`, `bureau/installer.sh` |
| Clics sur la barre : Applications et panneau rapide | ✅ 12 doubles-clics et 16 clics simples en session ; avant, 12 doubles-clics sur 12 refermaient l'écran | 0.9.8.2 | `bureau/ecrans/ecran.py`, `menus.py`, `centre.py` |
| Réglages des quatre habillages | ⚠️ pages vues sur LXQt 2.1 d'Ubuntu ; Wi-Fi, son et luminosité pas essayés là | 0.9.6.4 | `bureau/ecrans/reglages.py` |
| Veille du bureau (`veille_bureau`) | ✅ sur un vrai blocage de `pcmanfm-qt` | 0.9.6.4 | `bureau/pixel-os` |
| Effets riches et légers (`pixel-os effets`) | ⚠️ rendu logiciel seulement, jamais sur une vraie carte graphique | 0.9.6.5 | `bureau/xdg/picom.conf`, `bureau/pixel-os` |
| Mise à jour posée bureau ouvert, sans redémarrer | ❌ jamais essayée | 0.9.6.6 | `maj/pixel-os-maj`, `bureau/ecrans/avis.py`, `pixel-os rafraichis` |
| Couleur des dossiers (`pixel-os dossiers`) | ✅ bureau et Fichiers ouverts, clair et sombre, sur LXQt 2.1 d'Ubuntu | 0.9.6.8 | `bureau/ecrans/icones.py`, `bureau/pixel-os` |
| Pixstyle : Givre, Obsidienne, Prisme ; accueil, menus, grille, centre, Réglages, dock, clair et sombre | ⚠️ vus en session sur LXQt d'Ubuntu avec le picom 12.5 de Debian, en 1366 × 768 et 1920 × 1080, effets riches et légers. Sept changements d'apparence à la suite. Sons fabriqués, jamais entendus. Pas essayé : vraie carte graphique, Kvantum, deux écrans | 0.9.8.2 | `bureau/apparences/`, `bureau/ecrans/scene.py`, `bureau/ecrans/commun.py`, `bureau/pixel-os`, `bureau/installer.sh` |
| Dix fonds « Sobre et pro » | ✅ toutes les images vues ; trois essayés dans une session en 1440 × 900 | 0.9.6.13 | `bureau/sources/sobres.py`, `fonds.py`, `bureau/pixel-os` (couleur des noms d'icônes) |
| Fonds avec Pix et Pixelle, page des Réglages par famille | ✅ toutes les images vues | 0.9.6.11 | `bureau/sources/pantin.py`, `fonds.py`, `scenes.py`, `famille.py`, `bureau/ecrans/reglages.py` |
| Étape « Protection » de Pix : pare-feu | ⚠️ allumé d'un clic, relancé, PC sans IPv6, sur Ubuntu ; fenêtre de mot de passe simulée ; téléphone et imprimante pas essayés | 0.9.6.12 | `bienvenue/pixel-os-protection`, `bienvenue/pixel-os-bienvenue` |
| Points de retour (`pixel-os-protection retour` et `avant`) | ✅ vrai Pixel OS 0.9.6 en PC virtuel : premier point, point du lendemain, vraie restauration, document gardé ; ménage vérifié avec un faux Timeshift. Pas essayé : manque de place, vraie série de correctifs | 0.9.7.1 | `bienvenue/pixel-os-protection`, `bienvenue/installer.sh` |
| Alertes : disque fatigué, disque plein, batterie usée | ⚠️ trois messages vus en session avec de fausses mesures, bouton essayé, pas de répétition ; « disque plein » se tait en mode « Essayer sans installer », vérifié avec de fausses mesures ; jamais sur un vrai disque en fin de vie | 0.9.8 | `bureau/ecrans/sante.py` |
| Réglages : sortie du son, micro, résolution, second écran, messages | ⚠️ page vue et commandes vérifiées avec un faux son et deux faux écrans, retour après 15 s ; jamais sur deux vrais écrans | 0.9.8 | `bureau/ecrans/appareils.py`, `bureau/ecrans/reglages.py`, `bureau/pixel-os` |
| « Capturer l'écran » : écran, zone, film, texte | ⚠️ vus en session sur LXQt 2.1 d'Ubuntu, en 1366 × 768 : Impr. écran et Maj+Win+S, copie, enregistrement, film H.264 relu par FFmpeg, même après un arrêt brutal, texte français accentué, clic droit dans Fichiers, ajout de Tesseract d'un clic. Micro simulé. Pas essayé : vrai micro, VLC et téléphone, deux écrans, effets riches, paquets de Debian (tailles relevées sur les mêmes versions d'Ubuntu) | 0.9.8 | `bureau/ecrans/capture.py`, `bureau/ecrans/ecran.py`, `bureau/xdg/lxqt/globalkeyshortcuts.conf`, `logiciels/liste.txt` |
| Mises à jour signées (`recoit` dans `maj/pixel-os-maj`) | ⚠️ avec une clé d'essai : bonne signature acceptée ; fichier changé, autre clé et vieille version renommée refusés ; pas encore publiée : réessaie plus tard. Signature par GitHub jamais lancée | 0.9.8 | `maj/pixel-os-maj`, `.github/workflows/mise-a-jour.yml` |
| Mémoire pleine : avis, puis fermeture du plus lourd | ✅ PC virtuel de 2 Go : un programme trop gourmand est fermé en 5 s, 0,2 s d'attente au pire, la session reste. Avis vérifié avec de fausses mesures seulement | 0.9.8 | `bureau/ecrans/sante.py`, `bienvenue/installer.sh` |
| Envoyer à un appareil proche (LocalSend) | ❌ jamais installé : Flathub est refusé d'ici. Réglages et question vus en session | 0.9.8 | `logiciels/pixel-os-logiciels`, `logiciels/liste.txt` |
| Mise à jour du BIOS | ⚠️ avec un faux `fwupdmgr` : trouvé, rien à faire, sans Internet, pose ; la liste Secure Boot est écartée. Jamais sur un vrai BIOS | 0.9.8 | `bienvenue/pixel-os-bios` |
| « Installer et chiffrer » | ✅ PC virtuels, seul avec Secure Boot et à côté de Windows : mot de passe trop court refusé, clavier belge, ouverture jusqu'à la session. Un mot de passe faux affiche encore un message anglais | 0.9.8 | `cle-usb/installe`, `cle-usb/fabriquer.sh` |
| « Réparer » | ⚠️ outil essayé sur le même PC virtuel : imprimante en pause, service arrêté, installation coupée, place, réseau relancé. Page vue en session. Pas essayé : clic « Réparer » jusqu'au bout, son, Wi-Fi | 0.9.7.1 | `bienvenue/pixel-os-repare`, `bienvenue/pixel-os-bienvenue` |
| « Récupérer depuis Windows » | ⚠️ `essais/windows.py` ✅ sur un faux disque : accents, noms déjà pris, liens, fichier illisible, OneDrive en ligne, favoris, arrêt, relance, place. Page vue et cliquée en session, avec de faux `lsblk` et `udisksctl`. Jamais essayé : vrai disque NTFS, vrai OneDrive, vrai BitLocker, Brave ouvert ensuite avec ces favoris | 0.9.8 | `bienvenue/pixel-os-windows`, `bienvenue/pixel-os-bienvenue`, `belgique/favoris.py` |
| Réglages façon Windows 10 | ✅ s'ouvrent de nouveau ; cassés dans la 0.9.7.1 (`reparer` pris pour une page) | 0.9.8 | `bureau/ecrans/reglages.py` |
| Étape « Protection » de Pix : Proton VPN | ❌ jamais installé : son serveur est refusé d'ici. Seule la panne d'Internet est essayée. Proton ne le garantit que sur GNOME, pas sur LXQt | 0.9.6.12 | idem |
| Extension de signature | ✅ s'installe seule, parle au module 2.12, « aucun lecteur » | après 0.9.4 | `belgique/` |
| `belgique/` dans la clé | ✅ module eID relié dès la première session, lecteur en français | 0.9.5 | `cle-usb/fabriquer.sh`, `belgique/` |
| Liens de la documentation | ✅ `essais/liens.py` | 0.9.4 | toute page `.md` |
| Installation sans clé (partition HOPINSTALL), Secure Boot, Windows simulé | ✅ jusqu'à l'accueil ; Windows, récupération et 2e disque identiques au bit près ; menu après retrait de l'installateur | image 0.9.5 + nouveau `installe` | `cle-usb/installe`, `pixel-duo/engine/Catalog.ps1` |
| Sans clé, place insuffisante | ✅ s'arrête, table du disque inchangée | idem | `cle-usb/installe` |
| Installation par clé avec le nouveau `installe`, disque vide, Secure Boot | ✅ jusqu'à l'accueil | idem | `cle-usb/installe` |
| Pixel Duo : contrôles, compilation et ouverture sur un vrai Windows | ✅ Windows Server 2025 : lecture du disque, téléchargement, empreinte, refus faute de place | 0.1.1 | `pixel-duo/` |
| Pixel Duo : réduction de Windows, copie et menu de démarrage sur un vrai Windows | ❌ pas assez de place sur la machine de GitHub | | |
| Pixel Duo pour Debian 0.1.0 : clé USB | ✅ clé écrite depuis un PC virtuel Debian 13, identique à l'image 1.0, éjectée ; elle démarre en BIOS, UEFI et Secure Boot, jusqu'au bureau avec Secure Boot. Refus : disque interne, autre clé, trop petite, occupée, image incomplète, arrêt, fausse clé. Parcours complet en session LXQt, mot de passe compris, avec un fichier déjà là. Téléchargement essayé à part, reprise comprise. Pas essayé : vraie clé, Debian 12, GNOME | 0.1.0 | `pixel-duo/debian/` |
| Pixel Duo 0.1.0 sur un PC du président | ❌ `grub>` au redémarrage, reproduit puis corrigé en 0.1.1 | 0.1.0 | à refaire en 0.1.1 |
| Vrai PC | ✅ « tout fonctionne » selon l'association le 28 décembre 2026, sauf l'interface, parfois lente ; détail par matériel non noté | | |
| BitLocker | ❌ | | |
| Windows lancé depuis le menu avec Secure Boot | ❌ | | |
| Son, veille, batterie, luminosité, webcam, scanner, téléphone | ❌ | | |
| Dictée de Plume | ❌ | | |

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

- L'accueil dit « Release Candidate » depuis le 28 décembre 2026. Il vend d'abord : « prêt en moins de 10 minutes », sans jargon ni « code ouvert » ; le guide et les licences viennent après. Ses images (`docs/images/`) sont de vraies captures mises en scène en 3D, à refaire si le bureau change : 0.9.8 pour `repare`, `protection`, `pilotes`, `pix`, `reglages`, `son-ecran`, `alerte`, `mise-a-jour` et `fonds`, 0.9.6.4 pour les autres. Matériel simulé sur `pilotes`, `son-ecran` et `alerte`. À la sortie de la 0.9.8, retirer de l'accueil les mentions « bientôt » et « en préparation ».
- **But affiché** : devenir le système le plus facile à utiliser au quotidien. C'est un but, pas une promesse tenue : ne pas écrire « le plus facile » tout court.
- Debian 13 et LXQt. Plume obligatoire. Pix salue au démarrage.
- « Installer » reste le premier choix de la clé : un seul Enter suffit.
- **Chiffrement au choix**, dans le menu de la clé : `/boot` reste lisible, le reste est en LUKS2. Aucun double de la clé : un mot de passe perdu ne se récupère pas.
- Aucune question à l'installation, sauf si le disque contient déjà quelque chose ou s'il y a plusieurs disques. Le numéro 1 n'efface jamais un disque occupé. Une partition au contenu inconnu compte comme occupée.
- Français, clavier belge, compte `pixel`, session ouverte d'office.
- Ne pas écrire que les programmes Windows tournent grâce à Flatpak : c'est faux. Dire que beaucoup d'applications connues existent aussi sur Flathub (présence contrôlée le 26 décembre 2026).
- Belgique : logiciels officiels de l'État seulement, favoris aux adresses exactes, contrôlées une par une.  La liste de l'accueil doit suivre `belgique/favoris.txt` : `essais/liens.py` le vérifie.
- Mises à jour automatiques, jamais de redémarrage imposé.
- **Chaque version est proposée par un message clair**, correction ou ajout. Dans `docs/versions.md`, elle a donc une ligne « Type : … » et des points qui commencent en gras.
- **Menu de démarrage** : tout système trouvé sur un disque interne y figure, lancé par son propre programme de démarrage, pour que ses mises à jour ne cassent rien. Rien trouvé : le menu ne change pas.
- **Pilotes d'un clic, sans mot de passe** : seulement des paquets de Debian. Jamais un pilote que Secure Boot bloquerait.
- **Pix agit seul, mais prévient d'abord** : il cherche et montre ce qu'il a trouvé ; la personne décide.
- **Plus petit PC visé** : Core i3 et 2 Go de mémoire. Chaque ajout doit y rester léger.
- **Protection gratuite et sans limite, proposée par Pix** : pare-feu `ufw` d'un clic, Proton VPN en option. Le mot de passe reste demandé.
- **Mises à jour signées** : tout est prêt, rien ne change tant que `maj/cle-publique.pem` n'existe pas. Seul le président crée la clé (`maj/creer-cle.sh`), sur son ordinateur.
- **Une mise à jour ne demande pas de redémarrage** : demandée par la personne, elle se pose bureau ouvert ; faite toute seule, elle attend un clic ou le prochain allumage.
- **Ajouts et corrections passent par de petites mises à jour**, jamais par une réinstallation : version à quatre nombres (0.9.6.1). La clé ne se refait que pour une version à trois nombres, ou à la demande.
- **Les anciennes versions et les branches restent en ligne**, décidé le 2 janvier 2027 : on n'efface rien, même après la 1.0.
- **Pas de nouvelle clé USB avant la 1.0**, décidé le 1er janvier 2027, règle terminée avec la sortie de la 1.0 le 2 janvier : celle de la 0.9.8 est la dernière. D'ici là, uniquement des versions à quatre nombres (0.9.8.1, 0.9.8.2…) : trois nombres, comme 0.9.9, referaient la clé. Un défaut de l'installateur ne se corrige donc pas par une mise à jour : le signaler au président, qui décide.
- **Jamais de ligne de commande pour les utilisateurs** : une fenêtre, un bouton ou un fichier à ouvrir.
- **Un clic dans les Réglages et les menus, double-clic sur le bureau et dans les fichiers**, pour ne pas changer les habitudes.
- Pas de mot de passe pour les gestes courants. Il reste pour supprimer un logiciel, un paquet venu d'ailleurs, les sauvegardes et le Terminal.
- **La demande de mot de passe est la nôtre** (`bureau/ecrans/`) : elle suit le thème en cours et nomme toujours le programme. Si elle ne démarre pas, celle de LXQt prend sa place.
- **Nos icônes sont dessinées par le code**, en SVG, en trois familles : Pix, façon Windows, façon Mac (`bureau/ecrans/familles.py`). Une forme nouvelle s'ajoute dans `formes.py` et marche dans les trois. Jamais de copie des icônes ou logos de Microsoft et d'Apple.
- **Pixstyle** (Givre, Obsidienne, Prisme), choisi sur maquettes le 1er janvier 2027 : mêmes menus et mêmes mots que Pixel OS, en verre, avec la police Geist. Il se choisit ; il ne remplace l'apparence de personne. Pas de flou derrière le dock : picom flouterait toute sa fenêtre, plus large que lui.
- **Captures sans rien envoyer** : le texte d'une image est lu sur l'ordinateur, par Tesseract (30 Mo installés, d'office sur les prochaines clés). Le film utilise GStreamer et x264, déjà présents.
- Documentation sur le modèle du guide Fedora, avec nos propres phrases. Crédits et licences sur l'accueil.

## Pièges connus

- **Favoris non contrôlables d'ici** : wallonie.be ne répond pas à nos serveurs, et SNCB, TEC et mc.be bloquent les robots. Leur adresse est à ouvrir une fois sur un vrai PC.
- **sign.belgium.be n'a pas de page d'accueil** : le service pour les citoyens est esign.belgium.be.
- **`xserver-xorg-input-libinput` doit rester installé** : sans lui, ni clavier ni souris.
- **Secure Boot** : GRUB n'accepte que sa police intégrée (`loadfont unicode`).
- **« Fast Boot » du BIOS** : GRUB ne voit alors que le disque de démarrage (« no such device »). Le GRUB signé de Debian n'a pas de commande pour réveiller les autres.
- **`sfdisk -F` ignore l'option `-o`** : la place libre se calcule avec le début et la fin.
- **Pose d'une mise à jour au démarrage** : ne pas serrer sa limite de temps. À 60 s, un PC lent se retrouvait avec un bureau nu.
- **`pkexec` ne connaît pas `/usr/local`** : y écrire les chemins en entier.
- **Fenêtre noire sans carte graphique** : avec picom 12.5 en effets légers, la fenêtre active devient parfois noire quand la souris passe sur le dock. Vu sur le banc d'Ubuntu ; absent avec `use-damage` coupé. À vérifier sur un vrai PC.
- **Effets riches forcés sans carte graphique** : picom 12.5 peut figer l'image sur un écran virtuel, où il n'a pas de synchronisation verticale. Le mode automatique choisit alors les effets légers.
- **Banc d'essai sous Ubuntu** : son `/etc/gtk-3.0/settings.ini` passe avant le nôtre et rend des icônes blanches ; Debian n'a pas ce fichier. Une seule session à la fois : `pixel-os` arrête les modules par nom.
- **L'image doit rester sous 2 Gio**, limite de GitHub.
- **Les versions se publient à la main** : les sessions Claude ne peuvent ni créer de version, ni changer la description ou les mots-clés du dépôt. Préparer un lien prérempli `releases/new?tag=…`.
- **Pendant environ 20 minutes après une publication**, le lien de téléchargement ne marche pas : GitHub fabrique la clé.
- **Écrire la clé avec balenaEtcher** : hop la refuse. Pixel Duo, notre version modifiée, l'accepte.
- **Noms de fichiers sous Windows** : jusqu'à la 0.9.5, l'image n'a pas Joliet. Windows lit `_DISK` pour `.disk`, et GRUB s'arrête sur `grub>`. Pixel Duo 0.1.1 remet les vrais noms ; l'image a Joliet à partir de la suivante. Toujours essayer avec une copie faite **par Windows**.
- **`cle-usb/installe` est recopié dans `pixel-duo/engine/Installe.ps1`** : changer les deux ensemble, `pixel-duo/verifier.ps1` le contrôle. Changement de la 0.9.7 : sans effet pour les images que `Pixel-Duo.exe` 0.1.1 répare (0.9.5), il n'est donc pas refait. Pixel Duo refuse une image dont le script lui est inconnu.
- **`pixel-duo/Pixel-Duo.exe` est le fichier que les gens téléchargent** : après un changement, y recopier celui fabriqué par l'action « Pixel Duo ».
