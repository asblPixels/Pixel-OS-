"""Les petits sons de Pixstyle, façon verre : python3 sons.py DOSSIER. Calculés ici, aucun fichier à reprendre ailleurs."""
import array, math, sys, wave

# nom : [(note en Hz, début, durée en secondes, force)]
SONS = {
    'clic': [(1320, 0, 0.07, 0.35)],
    'ouverture': [(660, 0, 0.20, 0.30), (990, 0.05, 0.24, 0.26)],
    'fermeture': [(740, 0, 0.16, 0.24), (494, 0.05, 0.20, 0.22)],
}
TAUX = 48000


def calcule(notes):
    s = [0.0] * int(TAUX * (max(d + l for _, d, l, _ in notes) + 0.02))
    for f, debut, duree, force in notes:
        for n in range(int(TAUX * duree)):
            t = n / TAUX
            # attaque de 4 ms, puis extinction ; l'harmonique 2,76 donne le timbre du verre
            s[int(TAUX * debut) + n] += force * min(1, t / 0.004) * math.exp(-5 * t / duree) * (1 - n / (TAUX * duree)) * (math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * 2.76 * f * t))
    return array.array('h', (round(32767 * max(-1, min(1, v))) for v in s))


for nom, notes in SONS.items():
    with wave.open(f'{sys.argv[1]}/{nom}.wav', 'wb') as w:
        w.setparams((1, 2, TAUX, 0, 'NONE', ''))
        w.writeframes(calcule(notes).tobytes())
