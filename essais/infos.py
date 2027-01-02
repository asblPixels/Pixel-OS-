#!/usr/bin/env python3
"""La fiche « À propos » : des réponses connues de vrais PC donnent les bons textes. Sans écran."""
import pathlib, sys, types
ici = pathlib.Path(__file__).parent.parent / 'bureau/ecrans'
fichiers, reponses, pilotes = {}, {}, {}
sys.modules['centre'] = types.SimpleNamespace(commande=lambda *m, **_: reponses.get(m[0]))
sys.modules['commun'] = types.SimpleNamespace(lit=lambda c, defaut='': fichiers.get(c, defaut))
sys.path.insert(0, str(ici)); sys.dont_write_bytecode = True
import infos
infos.lien = lambda c: pilotes.get(c)  # jamais les pilotes de la machine qui fait l'essai

def verifie(vu, voulu): vu == voulu or sys.exit(f'Attendu : {voulu!r}\nReçu :    {vu!r}')
def dmi(**k): fichiers.clear(); fichiers.update({f'{infos.DMI}/{c}': v for c, v in k.items()})

dmi(sys_vendor='LENOVO', product_name='37612XG', product_version='Lenovo B590', bios_version='H9ET92WW', bios_date='03/27/2013', chassis_type='10')
verifie((infos.modele(), infos.genre(), infos.bios()), ('Lenovo B590 (37612XG)', 'Portable', 'H9ET92WW, du 27/03/2013'))
dmi(sys_vendor='Hewlett-Packard', product_name='HP Pavilion g6 Notebook PC'); verifie(infos.modele(), 'Hewlett-Packard HP Pavilion g6 Notebook PC')
dmi(sys_vendor='To Be Filled By O.E.M.', product_name='To Be Filled By O.E.M.', board_vendor='ASRock', board_name='H61M'); verifie(infos.modele(), 'ASRock H61M')
dmi(sys_vendor='OMEN', product_name='OMEN 15'); verifie(infos.modele(), 'OMEN 15')
dmi(); verifie((infos.modele(), infos.genre(), infos.bios(), infos.coeurs(), infos.batterie()), (None, None, None, None, {}))
fichiers['/proc/cpuinfo'] = '\n\n'.join(f'processor\t: {n}\nphysical id\t: 0\ncore id\t\t: {n % 2}' for n in range(4))
fichiers['/sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq'] = '2100000'
verifie(infos.coeurs(), '2 cœurs, 4 tâches à la fois, 2,1 GHz au plus')
reponses['lspci'] = '''0000:00:1b.0 "Audio device" "Intel Corporation" "7 Series/C216 Chipset Family High Definition Audio Controller" -r04 "Lenovo" "Device 21f6"
0000:01:00.0 "VGA compatible controller" "NVIDIA Corporation" "GK107 [GeForce GTX 650]" -ra1 "ASUSTeK Computer Inc." "Device 8428"
0000:02:00.0 "VGA compatible controller" "Advanced Micro Devices, Inc. [AMD/ATI]" "Thames [Radeon HD 7550M]" "HP" "Device 1"
0000:03:00.0 "Ethernet controller" "Realtek Semiconductor Co., Ltd." "RTL8111 Gigabit" "HP" "Device 2"
'''
pilotes['/sys/bus/pci/devices/0000:01:00.0/driver'] = 'nvidia'
verifie(infos.cartes(), {'carte_son': 'Intel 7 Series/C216 Chipset Family High Definition Audio Controller', 'graphique': 'NVIDIA GeForce GTX 650 (pilote nvidia)\nAMD Radeon HD 7550M', 'carte_reseau': 'Realtek RTL8111 Gigabit'})
reponses['lsblk'] = '''{"blockdevices":[{"name":"sda","model":"CT250MX500SSD1","size":250059350016,"rota":false,"tran":"sata","type":"disk","rm":false},
{"name":"sdb","model":null,"size":1000204886016,"rota":true,"tran":"usb","type":"disk","rm":false},{"name":"zram0","model":null,"size":4000000000,"rota":false,"tran":null,"type":"disk","rm":false}]}'''
verifie(infos.disques(), 'CT250MX500SSD1, 250 Go, SSD\nDisque, 1,0 To, externe')
reponses['xrandr'] = 'LVDS-1 connected primary 1366x768+0+0 (normal left) 344mm x 194mm\nHDMI-1 disconnected (normal)\nVGA-1 connected (normal left)'
verifie(infos.ecran(), '1366 × 768 points, 15,5 pouces')
verifie(infos.reseau()['connexion'], 'Pas de connexion')
print('La fiche « À propos » est juste.')
