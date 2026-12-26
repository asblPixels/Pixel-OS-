#!/usr/bin/env python3
"""Pilote un PC lancé par vm.sh : vm.py DOSSIER photo image.png | touche down ret… | ecritures | eteindre | quitter"""
import re, socket, subprocess, sys, time
dossier, action, *reste = sys.argv[1:]
s = socket.socket(socket.AF_UNIX); s.connect(dossier + '/mon.sock'); s.settimeout(1)

def ordre(texte):
    s.sendall((texte + '\n').encode()); time.sleep(.5)
    try: return s.recv(99999).decode(errors='replace')
    except OSError: return ''

time.sleep(.3); s.recv(9999)
if action == 'photo':
    ordre('screendump ecran.ppm'); subprocess.run(['convert', dossier + '/ecran.ppm', reste[0]], check=True)
elif action == 'touche':  # noms de QEMU : ret, down, shift-1…
    for t in reste: ordre('sendkey ' + t)
elif action == 'ecritures':  # sur le disque interne : doit rester à 0 pendant « Essayer »
    print(re.search(r'^d:.*?(wr_bytes=\d+)', ordre('info blockstats'), re.M).group(1))
else:
    ordre({'eteindre': 'system_powerdown', 'quitter': 'quit'}[action])
