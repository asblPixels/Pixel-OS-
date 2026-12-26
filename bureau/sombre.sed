# Du thème clair au thème sombre. Les fichiers du dépôt sont clairs, leur version sombre en est déduite :
# à l'installation pour les thèmes, à la bascule pour les réglages de l'utilisateur (pixel-os theme).
s/#FAFBFC/#1C242E/g
s/#F3F5F8/#232D38/g
s/#EDF0F3/#27313D/g
s/#DCE2E8/#3A4756/g
s/#D3DAE1/#4A5868/g
s/#B9C3CD/#566473/g
s/#C3CCD5/#566473/g
s/#5F6B78/#A3AFBC/g
s/#2A323C/#E9EDF1/g
s/#2B333D/#E9EDF1/g
s/#0A7C6A/#2FD3B8/g
s/#8CE5D5/#1F5E55/g
s/rgba(250, 251, 252,/rgba(17, 23, 31,/g
s/rgba(42, 50, 60,/rgba(255, 255, 255,/g
s/gtk-contained\.css/gtk-contained-dark.css/
# Barre et menu : symboles clairs
s/^iconTheme=Pixel-OS$/iconTheme=Pixel-OS-barre/
s/icon-theme: "Pixel-OS"/icon-theme: "Pixel-OS-barre"/
s/symbole\.svg/symbole-clair.svg/
