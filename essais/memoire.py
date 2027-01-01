#!/usr/bin/python3
"""Remplit la mémoire d'un PC d'essai et mesure le plus long moment sans réponse (essais/pc.sh, cas deux-go)."""
import mmap, os, subprocess, sys, time

if sys.argv[1:] == ['mange']:  # un programme trop gourmand : des données impossibles à comprimer, relues sans cesse
    tas = []
    while True:
        tas.append(bytearray(os.urandom(16 << 20)))
        for b in tas: b[::4096] = bytes(len(range(0, len(b), 4096)))

sortie = open('/var/tmp/essai-memoire.txt', 'w')
lit = lambda c: open(c).read().strip() if os.path.exists(c) else 'absent'
print('réglages du noyau :', lit('/sys/kernel/mm/lru_gen/enabled'), lit('/sys/kernel/mm/lru_gen/min_ttl_ms'), file=sortie, flush=True)
# Comme un programme ouvert : il relit ses propres fichiers, que le noyau pourrait avoir chassés.
plus_gros = max((os.path.join(d, f) for d, _, fs in os.walk('/usr/lib/x86_64-linux-gnu') for f in fs if not os.path.islink(os.path.join(d, f))), key=os.path.getsize)
with open(plus_gros, 'rb') as f: page = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
mange = subprocess.Popen([sys.executable, __file__, 'mange'])
debut = avant = time.monotonic(); pire = 0
while time.monotonic() < debut + 150 and mange.poll() is None:
    sum(page[i] for i in range(0, len(page), 4096))
    ici = time.monotonic(); pire, avant = max(pire, ici - avant), ici
    time.sleep(.1)
fini = mange.poll()
if fini is None: mange.kill()
print(f'gourmand : {"fermé par le noyau" if fini == -9 else fini} après {time.monotonic() - debut:.0f} s ; plus long silence {pire:.1f} s', 'OK' if fini == -9 and pire < 5 else 'RATÉ', file=sortie, flush=True)
