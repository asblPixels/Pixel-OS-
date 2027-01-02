# Pixel Duo pour Debian et Pixel OS

Fabrique une clé USB de Pixel OS qui démarre en ancien BIOS, en UEFI et avec Secure Boot.

## Ce qu'il faut

- Debian 12 ou plus récent, ou Pixel OS, avec un bureau
- Une clé USB de 4 Go ou plus : **tout son contenu est effacé**
- Internet et 2,1 Go libres, ou le fichier `pixel-os.iso` déjà sur le PC

## Comment faire

1. Ouvrez [Pixel-Duo.deb](https://github.com/asblPixels/Pixel-OS-/raw/main/pixel-duo/debian/Pixel-Duo.deb), ou `sudo apt install ./Pixel-Duo.deb`.
2. Branchez la clé et ouvrez Pixel Duo.
3. « Créer la clé », puis « Effacer et créer ».

L'image téléchargée reste dans `~/.cache/pixel-duo` : la clé suivante va plus vite.

## Ce qui protège vos fichiers

- Seuls les disques USB sont proposés, jamais un disque interne ni celui d'où le système tourne.
- Un disque externe n'est jamais choisi d'avance.
- Si la clé est changée entre le choix et l'écriture, rien n'est effacé.
- L'image est contrôlée avant, et la clé relue en entier après. Une fausse clé est refusée.
- Une écriture interrompue laisse une clé vide, pas une clé qui démarre à moitié.

« J'ai déjà le fichier » accepte aussi les images d'autres Linux. Celles de Windows sont refusées : copiées ainsi, elles ne démarrent pas.

## Fabriquer le paquet

`sh pixel-duo/debian/fabriquer.sh pixel-duo/debian`. Après un changement dans `fichiers/`, augmentez `version` et refaites `Pixel-Duo.deb` : c'est le fichier que les gens téléchargent.
