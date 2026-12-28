<div align="center">

# Introduction à Pixel OS

**Le système d'exploitation de l'[ASBL Pixel's](https://www.asblpixels.be). La simplicité pour tous, sans rien sacrifier.**

<img src="docs/demarrage.gif" width="600" alt="Écran de démarrage de Pixel OS : le robot Pix lève le bras et salue, avec le texte « Bonjour ! Votre ordinateur démarre »">

Version 0.9, Release Candidate · Basé sur Debian 13 « Trixie » · En français · Gratuit, code libre

**[Télécharger](https://github.com/asblPixels/Pixel-OS-/releases/latest) · [Essayer](docs/essayer.md) · [Installer](docs/installation.md) · [Sans clé USB](#pixel-duo--installer-sans-clé-usb) · [Obtenir de l'aide](#aide-et-contact)**

</div>

<sub>ASBL Pixel's · Dernière mise à jour : décembre 2026</sub>

**Contenu**

- [Qu'est-ce que l'ASBL Pixel's ?](#quest-ce-que-lasbl-pixels-)
- [Qu'est-ce que Pixel OS ?](#quest-ce-que-pixel-os-)
  - [Fait pour la Belgique](#fait-pour-la-belgique)
- [Pixel OS de tout près](#pixel-os-de-tout-près)
- [Suivre le guide](#suivre-le-guide)
- [Installer en trois étapes](#installer-en-trois-étapes)
- [Déjà installé ? Mettre à jour](#déjà-installé--mettre-à-jour)
- [Pixel Duo : installer sans clé USB](#pixel-duo--installer-sans-clé-usb)
- [État du projet](#état-du-projet)
- [Aide et contact](#aide-et-contact)
- [Crédits et remerciements](#crédits-et-remerciements)
- [Licence](#licence)

Bienvenue sur Pixel OS, nous sommes ravis de vous accueillir ! Ce guide vous aide à bien commencer : essayer le système, l'installer, puis vous en servir chaque jour. Vous n'avez besoin d'aucune connaissance en informatique.

> [!NOTE]
> **Release Candidate : la dernière étape avant la version 1.0.** Pixel OS est fonctionnel. Il reste quelques soucis d'interface : des ralentissements et des clics parfois mal pris en compte. Comme avant toute installation, sauvegardez d'abord vos fichiers.

## Qu'est-ce que l'ASBL Pixel's ?

L'ASBL Pixel's est une association sans but lucratif, créée en 2024 à Boussu, en Belgique. Elle répare des ordinateurs, récupère des données et forme au numérique.

Beaucoup d'ordinateurs fonctionnent encore très bien, mais Windows 11 les refuse. Chez Pixel's, nous préférons les réparer et leur donner une seconde vie. Reste une difficulté : un système léger demande souvent des réglages, et celui qui reçoit le PC n'a pas à les connaître. Pixel OS fait ce travail une fois, pour tout le monde.

### Notre philosophie

La même que celle de l'ASBL : **la simplicité pour tous, mais pas au détriment du reste.**

- **Simple.** Les tâches de tous les jours doivent tenir en trois clics maximum.
- **Pas bridé.** Les outils avancés sont rangés, pas supprimés. Un réglage les fait revenir.
- **Familier.** Vous venez de Windows ou d'un Mac ? Le bureau peut prendre la même disposition.
- **Sûr.** Les corrections de sécurité s'installent seules, sans redémarrage imposé.
- **Respectueux.** Pas de compte à créer. Pixel OS n'envoie aucune donnée à l'ASBL.

### Notre langue

Pixel OS et sa documentation sont écrits en français, avec un clavier belge. D'autres langues pourront venir : [votre aide est la bienvenue](docs/contribuer.md).

## Qu'est-ce que Pixel OS ?

Pixel OS est un **système d'exploitation** : le logiciel qui fait marcher l'ordinateur et permet d'ouvrir tous les autres, comme Windows ou macOS. Il est complet. Le démarrage, le bureau, les pilotes, les applications, les mises à jour et l'aide sont compris.

### Une base solide : Debian et Linux

Pixel OS appartient à la famille **Linux**. Son code est ouvert : chacun peut le télécharger, l'utiliser, l'étudier et l'améliorer. Des bénévoles et des entreprises du monde entier y travaillent.

Il est basé sur **Debian 13 « Trixie »**, un système réputé pour sa stabilité et développé depuis 1993. Les logiciels et les corrections de sécurité viennent de Debian. Pixel's choisit, règle, habille et rassemble le tout.

### Pour qui ?

Pixel OS est fait pour vous si :

- votre ordinateur marche encore, mais ne peut pas passer à Windows 11 ;
- vous voulez écrire, aller sur Internet, lire vos courriels et regarder des vidéos, sans rien régler ;
- vous préférez garder vos données chez vous.

**Vos applications sont sans doute déjà là.** Chrome, Edge, Firefox, Spotify, Discord, Zoom, Steam, Telegram et bien d'autres existent aussi pour Linux. Elles s'installent en quelques clics depuis la Logithèque, grâce à Flatpak. [Voyez la liste](docs/utiliser.md#retrouver-ses-applications-de-windows).

**Ce n'est pas le bon choix** si vous dépendez d'un logiciel réservé à Windows, comme Photoshop ou certains jeux.

### Fait pour la Belgique

Impôts, pension, santé, banque : les démarches belges sont prêtes dès le premier démarrage.

- **Carte d'identité (eID).** Le logiciel officiel de l'État est installé. Branchez un lecteur, glissez la carte : vous lisez vos données et changez votre code PIN.
- **Connexion aux administrations.** Brave reconnaît la carte pour CSAM, Tax-on-web, Mypension et les autres. Avec itsme, le téléphone suffit.
- **Signature de documents.** L'extension officielle BeIDConnect est déjà dans Brave, pour signer sur [esign.belgium.be](https://esign.belgium.be).
- **Banques.** Leurs sites s'ouvrent dans Brave. Avec itsme ou le boîtier qui affiche un code, il n'y a en principe rien à installer.

<img src="docs/favoris.png" width="700" alt="Brave avec ses dossiers de favoris belges ; le dossier Administration est ouvert et montre Belgium.be, Ma eBox, CSAM, Tax-on-web et d'autres sites">

**47 sites belges sont déjà dans les favoris**, rangés en six dossiers. Passer par eux évite les faux sites reçus par courriel ou SMS. Vous pouvez les modifier ou les supprimer.

<details>
<summary><b>Voir tous les favoris</b></summary>

| Dossier | Sites |
|---|---|
| **Administration** | [Belgium.be, le portail de l'État](https://www.belgium.be/fr) · [Ma eBox, courrier officiel](https://myebox.be/fr) · [CSAM, gérer mes accès](https://www.csam.be/fr/index.html) · [Mon dossier, registre national](https://mondossier.rrn.fgov.be) · [Tax-on-web, déclaration d'impôts](https://finances.belgium.be/fr/E-services/tax-on-web) · [MyMinfin, mes impôts](https://eservices.minfin.fgov.be/myminfin-web/) · [Wallonie.be](https://www.wallonie.be/fr) · [Mon Espace, démarches wallonnes](https://monespace.wallonie.be) · [Fédération Wallonie-Bruxelles](https://www.federation-wallonie-bruxelles.be) · [Just-on-web, justice](https://justonweb.be/fr) · [Banque-Carrefour des Entreprises](https://kbopub.economie.fgov.be/kbopub/zoeknummerform.html?lang=fr) · [Mobilité, permis et véhicules](https://mobilit.belgium.be/fr) · [Signer un document avec l'eID](https://esign.belgium.be) · [Logiciel eID, aide](https://eid.belgium.be/fr) |
| **Santé et famille** | [MaSanté](https://www.masante.belgique.be) · [INAMI](https://www.inami.fgov.be/fr) · [Handicap, SPF Sécurité sociale](https://handicap.belgium.be/fr) · [FAMIWAL, allocations familiales](https://www.famiwal.be) · [Mutualité chrétienne](https://www.mc.be/fr) · [Solidaris Wallonie](https://www.solidaris-wallonie.be) |
| **Travail, école et pension** | [Mypension](https://www.mypension.be/fr) · [Sécurité sociale](https://www.socialsecurity.be) · [Le Forem](https://www.leforem.be) · [ONEM](https://www.onem.be) · [Student at Work, jobs étudiants](https://www.studentatwork.be/fr/index.html) · [Enseignement.be](https://www.enseignement.be) · [Allocations d'études](https://allocations-etudes.cfwb.be) |
| **Banques** | [Argenta](https://www.argenta.be/fr.html) · [Belfius](https://www.belfius.be/retail/fr/index.aspx) · [Beobank](https://www.beobank.be/fr/particulier) · [BNP Paribas Fortis](https://www.bnpparibasfortis.be/fr/public/particuliers) · [CBC](https://www.cbc.be/particuliers/fr.html) · [Crelan](https://www.crelan.be/fr/particuliers) · [ING](https://www.ing.be/fr/particuliers) · [KBC](https://www.kbc.be/particuliers/fr.html) · [itsme](https://www.itsme-id.com/fr-BE) |
| **Urgences et sécurité** | [Card Stop, bloquer ma carte (078 170 170)](https://cardstop.be/fr/home.html) · [Safeonweb, reconnaître une arnaque](https://safeonweb.be/fr) · [ConsumerConnect, signaler une arnaque](https://consumerconnect.be) · [Police](https://www.police.be/fr) · [112, urgences](https://112.be/fr) |
| **Vie pratique** | [Commune de Boussu](https://www.boussu.be) · [SNCB, trains](https://www.belgiantrain.be/fr) · [TEC, bus](https://www.letec.be) · [bpost](https://www.bpost.be/fr) · [IRM, météo](https://www.meteo.be/fr/belgique) · [RTBF, actualité](https://www.rtbf.be) |

</details>

Pixel's ASBL n'est liée ni à ces institutions, ni à ces banques. Un lien ne marche plus ? [Signalez-le](docs/contribuer.md#signaler-un-problème).

Ces outils sont dans la clé depuis la **version 0.9.5**. Sur un Pixel OS plus ancien : [téléchargez la mise à jour](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/Mettre-a-jour-Pixel-OS.desktop), ouvrez-la et cliquez sur « Exécuter ». [Pas à pas](docs/utiliser.md#télécharger-la-mise-à-jour).

Le lecteur de cartes n'a pas encore été essayé avec une vraie carte. [Le mode d'emploi complet](docs/utiliser.md#carte-didentité-banque-et-administration).

### Un bureau léger et familier

<img src="docs/bureau.png" width="800" alt="Bureau bleu et sarcelle avec Pix qui salue, une barre fine en haut avec Activités, la date et l'heure, et un dock arrondi en bas">

Nous avons choisi le bureau **[LXQt](https://lxqt-project.org)** parce qu'il demande peu à l'ordinateur, puis nous l'avons habillé. Il a sa propre apparence, et peut aussi prendre la disposition de Windows 10, de Windows 11 ou d'un Mac, en clair ou en sombre, avec huit couleurs au choix.

Pour les documents, nous utilisons **Plume**, le traitement de texte de l'ASBL, et **LibreOffice** pour les tableaux et les présentations. **Brave** sert à aller sur Internet, **Thunderbird** au courrier et **VLC** à la musique et aux vidéos.

## Pixel OS de tout près

De vraies captures d'écran, vues de près. Ce sont les petits détails qui rendent un ordinateur agréable.

<img src="docs/gros-plans/pix.jpg" width="800" alt="Gros plan sur Pix, le robot de Pixel OS, qui salue">

**Voici Pix.** Il vous accueille au démarrage, vous guide pendant l'installation et vous présente le système.

<table>
<tr><td width="50%" valign="top"><img src="docs/gros-plans/windows.jpg" alt="Menu façon Windows, avec Favoris, Fichiers, Internet, Courriel et Plume"><br><b>Vous connaissez déjà</b><br>Le menu est là où vous le cherchez, avec des noms simples.</td><td width="50%" valign="top"><img src="docs/gros-plans/mac.jpg" alt="Coin d'une fenêtre façon Mac, avec trois boutons ronds à gauche"><br><b>Ou plutôt façon Mac ?</b><br>Trois apparences au choix. Le changement est immédiat, sans redémarrer.</td></tr>
<tr><td width="50%" valign="top"><img src="docs/gros-plans/sombre.jpg" alt="Fenêtre Fichiers en thème sombre"><br><b>Doux pour les yeux, le soir</b><br>Un clic sur « Clair ou sombre » et tout le bureau suit.</td><td width="50%" valign="top"><img src="docs/gros-plans/recherche.jpg" alt="Recherche d'applications et grandes icônes"><br><b>Tout se trouve en un instant</b><br>La touche Windows montre toutes les applications, avec une recherche.</td></tr>
<tr><td width="50%" valign="top"><img src="docs/gros-plans/plume.jpg" alt="Ruban de Plume, avec Fichier, Accueil et Coller"><br><b>Vos documents Word s'ouvrent ici</b><br>Plume est déjà installé : pas de compte, et pas besoin d'Internet.</td><td width="50%" valign="top"><img src="docs/gros-plans/dictee.jpg" alt="Bouton Dicter, avec un micro, dans le ruban de Plume"><br><b>Parlez, Plume écrit</b><br>Le bouton « Dicter » est dans le ruban, à portée de main.</td></tr>
<tr><td width="50%" valign="top"><img src="docs/gros-plans/belgique.jpg" alt="Favoris belges dans Brave : Belgium.be, Ma eBox, CSAM, Tax-on-web"><br><b>La Belgique, déjà dans les favoris</b><br>47 sites rangés par thème, pour éviter les faux liens.</td><td width="50%" valign="top"><img src="docs/gros-plans/tableur.jpg" alt="Un petit budget ouvert dans le tableur LibreOffice"><br><b>Le budget du mois, sans abonnement</b><br>Le tableur et les présentations sont compris.</td></tr>
<tr><td width="50%" valign="top"><img src="docs/gros-plans/duo.jpg" alt="Barre de Pixel Duo qui réserve 100 Go à Pixel OS, et bouton Installer"><br><b>Glissez, c'est réglé</b><br>Pixel Duo fait de la place à côté de Windows, sans clé USB.</td><td width="50%" valign="top"><img src="docs/gros-plans/demarrage.jpg" alt="Menu de démarrage avec Pixel OS, Options avancées et Windows"><br><b>Gardez Windows, si vous voulez</b><br>À chaque démarrage, vous choisissez l'un ou l'autre.</td></tr>
<tr><td width="50%" valign="top"><img src="docs/gros-plans/cle.jpg" alt="Menu de la clé USB : Installer Pixel OS ou Essayer sans installer"><br><b>Essayez avant de vous décider</b><br>Depuis la clé, « Essayer sans installer » ne modifie rien sur votre ordinateur.</td><td width="50%" valign="top"><img src="docs/gros-plans/aide.jpg" alt="Page d'aide avec le téléphone, WhatsApp, l'e-mail et le site de l'ASBL"><br><b>De vraies personnes derrière</b><br>L'ASBL est à Boussu, et ses coordonnées sont dans le système.</td></tr>
</table>

<details>
<summary><b>Voir toutes les captures en entier</b></summary>

<table>
<tr><td width="50%" align="center"><img src="docs/bureau.png" alt="Le bureau"><br>Le bureau</td><td width="50%" align="center"><img src="docs/menu.png" alt="Les applications"><br>Les applications</td></tr>
<tr><td width="50%" align="center"><img src="docs/windows.png" alt="Façon Windows 10"><br>Façon Windows 10</td><td width="50%" align="center"><img src="docs/mac.png" alt="Façon Mac"><br>Façon Mac</td></tr>
<tr><td width="50%" align="center"><img src="docs/fichiers.png" alt="Thème clair"><br>Thème clair</td><td width="50%" align="center"><img src="docs/sombre.png" alt="Thème sombre"><br>Thème sombre</td></tr>
<tr><td width="50%" align="center"><img src="docs/plume.png" alt="Plume"><br>Plume</td><td width="50%" align="center"><img src="docs/tableur.png" alt="Tableur"><br>Tableur</td></tr>
<tr><td width="50%" align="center"><img src="docs/connexion.png" alt="Connexion"><br>Connexion</td><td width="50%" align="center"><img src="docs/a-propos.png" alt="Aide et contact"><br>Aide et contact</td></tr>
<tr><td width="50%" align="center"><img src="docs/menu-cle.png" alt="Menu de la clé USB"><br>Menu de la clé USB</td><td width="50%" align="center"><img src="docs/choix.png" alt="Choix au démarrage"><br>Choix au démarrage</td></tr>
</table>

<img src="docs/installation.png" width="800" alt="Trois temps de l'installation : Enter, la barre de progression, puis « C'est prêt ! »">

<img src="docs/fonds.jpg" width="800" alt="Galerie des vingt et un fonds d'écran">

</details>

La suite dans la [visite en images](docs/decouvrir.md).

## Suivre le guide

Lisez les chapitres dans l'ordre, ou allez droit à celui qu'il vous faut.

1. **Introduction** : vous y êtes.
2. **[Essayer Pixel OS](docs/essayer.md)** : préparer la clé USB et tester, sans rien installer.
3. **[Installer définitivement](docs/installation.md)** : sauvegarder, installer, garder Windows à côté.
4. **[Pixel OS au quotidien](docs/utiliser.md)** : le bureau, les applications, l'imprimante, les jeux, les sauvegardes.
5. **[Dépannage](docs/depannage.md)** : un problème, une solution.

Pour aller plus loin : [Visite en images](docs/decouvrir.md) · [Guide technique](docs/technique.md) · [Notes de version](docs/versions.md) · [Contribuer](docs/contribuer.md) · [Licences](docs/licences.md)

## Installer en trois étapes

> **L'installation efface tout le contenu de l'ordinateur**, sauf si vous [gardez Windows à côté](docs/installation.md#garder-windows-à-côté). Sauvegardez d'abord vos fichiers.

1. Téléchargez **[pixel-os.iso](https://github.com/asblPixels/Pixel-OS-/releases/latest/download/pixel-os.iso)**.
2. Écrivez-le sur une clé USB de 4 Go ou plus avec [balenaEtcher](https://etcher.balena.io).
3. Démarrez l'ordinateur sur la clé et appuyez sur Enter.

L'identifiant est `pixel` et le mot de passe `pixel` : changez-le au premier démarrage. Tout est détaillé dans [Installer définitivement](docs/installation.md).

## Déjà installé ? Mettre à jour

Pixel OS se met à jour tout seul. Pour vérifier vous-même : « Réglages », puis « Mises à jour » (à partir de la 0.9.6.1).

Une version plus ancienne, ou pas d'Internet ? Pas besoin de la clé complète : [téléchargez la mise à jour](docs/utiliser.md#télécharger-la-mise-à-jour), 8 Mo.

## Pixel Duo : installer sans clé USB

**Pas de clé sous la main ?** Pixel Duo est un petit logiciel Windows qui installe Pixel OS **à côté de Windows**, sans clé, sans DVD et sans réglage du BIOS dans la plupart des cas. À chaque démarrage, vous choisissez l'un ou l'autre.

<img src="docs/pixel-duo.png" width="700" alt="Fenêtre de Pixel Duo : « Installer Pixel OS à côté de Windows, avec 100 Go », et une barre qui partage le disque entre Windows et Pixel OS">

**[Télécharger Pixel-Duo.exe](https://github.com/asblPixels/Pixel-OS-/raw/main/pixel-duo/Pixel-Duo.exe)** (moins de 1 Mo)

Ce qu'il fait pour vous :

- **Il télécharge Pixel OS** et contrôle que le fichier est intact. Il accepte aussi un `pixel-os.iso` déjà présent.
- **Il fait de la place.** Vous glissez une barre pour choisir la taille, il réduit Windows sans toucher à vos fichiers.
- **Il ne change rien avant votre accord.** Il vérifie d'abord le PC, et s'arrête s'il ne convient pas.
- **Il prépare le redémarrage.** Pix installe ensuite Pixel OS tout seul, uniquement dans la place réservée.
- **Il annule tout** tant que Pixel OS n'est pas installé. Une fois Pixel OS en place, il retire l'installateur et rend son espace à Windows quand c'est possible.

En quatre étapes : ouvrez le logiciel, choisissez la taille, cliquez sur « Installer », redémarrez. [Le mode d'emploi complet](docs/installation.md#sans-clé-usb-avec-pixel-duo).

| Il vous faut | |
|---|---|
| Windows | 10 (version 1803 ou plus récente) ou 11 |
| Ordinateur | Démarrage UEFI et disque GPT, presque tous depuis 2012. Les plus anciens demandent une clé |
| Place libre | Environ 47 Go sur `C:` |

> [!IMPORTANT]
> **Pixel Duo est fonctionnel à partir de la version 0.1.1**, celle du lien ci-dessus. Elle corrige l'arrêt sur l'écran `grub>` au redémarrage. Si vous avez gardé la 0.1.0, téléchargez-le à nouveau. Avant de commencer, sauvegardez vos fichiers et notez votre [clé de récupération BitLocker](docs/installation.md#sans-clé-usb-avec-pixel-duo).

Pixel Duo est une version modifiée de [hop](https://github.com/Arjun-Ingole/hop), d'Arjun Ingole. [Son code](pixel-duo/).

## État du projet

Pixel OS est en **Release Candidate** : tout est en place, il reste à polir l'interface avant la version 1.0. [Dites-nous ce qui ne va pas](docs/contribuer.md#signaler-un-problème), c'est ainsi qu'il y arrivera.

| | |
|---|---|
| ✅ Fonctionnel | Le système : clé USB, essai sans installer, installation, démarrage, bureau, applications et mises à jour |
| ✅ Fonctionnel | Pixel Duo, à partir de la version 0.1.1 |
| 🔧 À corriger | L'interface : quelques ralentissements, et des clics parfois mal pris en compte |
| ⏳ À confirmer | La carte d'identité, avec un vrai lecteur et une vraie carte |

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
| [Logiciel eID](https://eid.belgium.be) et [BeIDConnect](https://github.com/Fedict/fts-beidconnect) | Carte d'identité et signature | SPF Stratégie et Appui (BOSA), Zetes et contributeurs | LGPL 3 ; MIT |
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

**Pixel Duo** est une version modifiée de [hop](https://github.com/Arjun-Ingole/hop), créé par **Arjun Ingole** et publié sous licence MIT. Il utilise la police [Instrument Sans](https://github.com/Instrument/instrument-sans) (SIL OFL 1.1). hop n'est pas associé à Pixel OS.

### La liste complète

**[Tous les paquets installés, avec leurs auteurs et leurs licences](docs/licences.md)** : 1 615 paquets, issus de 952 projets. Sur un ordinateur Pixel OS, le texte d'origine de chaque licence se trouve dans `/usr/share/doc/`.

### Pixel OS

Pixel OS est imaginé, dirigé et publié par l'**ASBL Pixel's**, à Boussu :

- **Mehdy Sghaiar**, président-directeur, à l'origine du projet
- **Stéphane Quain**, administrateur, pour sa contribution à Plume

Une grande partie du travail (code, habillage, documentation et essais sur PC virtuels) a été réalisée avec [Claude Code](https://claude.com/claude-code), l'assistant de programmation d'Anthropic, sous la direction de l'association.

Un oubli ou une erreur dans ces crédits ? [Dites-le-nous](#aide-et-contact), nous corrigerons.

## Licence

Le code de Pixel OS est sous [GNU GPL version 3](LICENSE), sauf Pixel Duo, sous [licence MIT](pixel-duo/LICENSE). Chaque logiciel installé garde [sa propre licence](docs/licences.md). La police Exo 2, fournie avec Pixel OS, est sous licence [SIL Open Font 1.1](bureau/partage/fonts/truetype/pixel-os/OFL-Exo2.txt).

Pixel OS repose sur Debian, mais n'est ni édité ni approuvé par le projet Debian. Debian est une marque de Software in the Public Interest, Inc. GNOME, Windows et Mac appartiennent à leurs propriétaires : les apparences s'en inspirent, sans reprendre leurs logos ni leurs images.

---

**[Essayer Pixel OS](docs/essayer.md) →**

Envie d'aider ? [Voyez comment contribuer](docs/contribuer.md).
