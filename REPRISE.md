# Reprise

À lire seul en début de session. Une page au plus : on remplace, on n'ajoute pas.

## Maintenant (2 janvier 2027)

- Publiée : **1.0**, le 2 janvier 2027, mise à jour et clé USB vérifiées en ligne. Rien en attente de publication.
- Attendu du président : la 1.0 vue sur de vrais PC (mise à jour et clé). Ne rien effacer : ni anciennes versions, ni branches (décidé le 2 janvier 2027).
- **Prochaine mise à jour, sujet unique (demandé le 2 janvier 2027) : importer les identifiants et mots de passe dans Brave**, avec les favoris, depuis Chrome, Firefox, Opera, Brave, Edge, Floorp, Zen et Safari, classés par type. Détail dans `SUIVI.md`, « Mots de passe ». Attendre l'accord du président sur la méthode avant de coder.
- Ensuite : 1. mesurer la lenteur sur le PC concerné ; 2. essais sur vrai matériel (Pixstyle, carte d'identité, Windows) ; 3. clé des mises à jour signées, créée par le président seul.

## Déjà fait, à ne pas refaire

- Pixel Duo pour Debian et Pixel OS (`pixel-duo/debian/`) : fabrique la clé USB, essayé sur PC virtuels ; reste une vraie clé.
- Pixstyle, trois familles d'icônes, corbeille, sons, dock qui grossit : codés et vus en session, effets riches et légers.
- Bouton Pix (`pix.svg`) dans toutes les barres ; Windows 11 et Prisme partagent la barre flottante et l'accueil à cartes, comme les maquettes : vus en session.
- Page « À propos » des Réglages : faite, à voir sur un vrai PC (batterie, numéro de série, cartes).
- Clavier à l'écran : thème Onboard à notre style, vu dans six apparences.
- Double-clic sur la barre, « Capturer l'écran » absent de la grille, coins noirs : corrigés.
- Vitesse mesurée : menus 30 à 220 ms, apparence 2 s environ. Rien à gagner là sans mesure sur un vrai PC lent.

## Où chercher

| Sujet | Fichier |
|---|---|
| Changer d'apparence, de thème, d'icônes | `bureau/pixel-os` |
| Fenêtres communes, verre, sons | `bureau/ecrans/commun.py` |
| Accueil ; celui de Pixstyle | `bureau/ecrans/accueil.py` ; `scene.py` |
| Icônes | `bureau/ecrans/familles.py`, `formes.py`, `icones.py` |
| Réglages ; fiche « À propos » | `bureau/ecrans/reglages.py` (`RANGS`, `plan_*`) ; `infos.py` |
| Clavier à l'écran | `bureau/clavier/`, fonction `clavier` de `bureau/pixel-os` |
| Pose des fichiers et des thèmes | `bureau/installer.sh` |
| Barres, couleurs des effets | `bureau/apparences/`, `bureau/xdg/picom.conf` |

## Vérifier

- Toujours : `essais/controle.sh`, quelques secondes, aussi lancé par GitHub.
- Si l'affichage change : `essais/bureau.sh`, seulement l'écran touché, une photo.
- Un essai précis : `grep` dans `SUIVI.md`, jamais tout le fichier.
