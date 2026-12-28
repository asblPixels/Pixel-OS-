"""Boutons et bords des fenêtres (thème xfwm4), dessinés en grand puis réduits pour des traits lisses.
uv run --with pillow bureau/sources/fenetres.py"""
from pathlib import Path
from PIL import Image, ImageDraw

THEMES = Path(__file__).parents[1] / "partage/themes"
K = 8  # échelle


def bouton(sortie, nom, etat, l, h, trait, b, rond=None, r=14, carre=None):
    """l x h : taille ; b : demi-côté du symbole ; rond ou carre : couleur derrière lui."""
    i = Image.new("RGB", (l * K, h * K), carre or FOND)
    d = ImageDraw.Draw(i)
    x, y, r, b = l * K // 2, h * K // 2, r * K, b * K
    if rond:
        d.ellipse((x - r, y - r, x + r, y + r), fill=rond)
    e = round(1.7 * K)

    def ligne(*points):
        d.line(points, fill=trait, width=e, joint="curve")
        for px, py in (points[0], points[-1]):
            d.ellipse((px - e / 2, py - e / 2, px + e / 2, py + e / 2), fill=trait)

    if not trait:
        pass
    elif nom == "close":
        ligne((x - b, y - b), (x + b, y + b))
        ligne((x - b, y + b), (x + b, y - b))
    elif nom == "hide":
        ligne((x - b, y), (x + b, y))
    elif nom == "maximize":
        d.rounded_rectangle((x - b, y - b, x + b, y + b), radius=2 * K, outline=trait, width=e)
    else:  # fenêtre agrandie : deux carrés
        p = 1.8 * K
        d.rounded_rectangle((x - b + p, y - b - p / 2, x + b + p / 2, y + b - p), radius=2 * K, outline=trait, width=e)
        d.rounded_rectangle((x - b - p / 2, y - b + p, x + b - p, y + b + p / 2), radius=2 * K, fill=rond or carre or FOND, outline=trait, width=e)
    i.resize((l, h), Image.LANCZOS).save(sortie / f"{nom}-{etat}.png")


def bords(sortie, h, coin):
    for etat in ("active", "inactive"):
        for nom, taille in {**{f"title-{n}": (8, h) for n in range(1, 6)}, "top-left": (coin, h), "top-right": (8, h),
                            "left": (3, 8), "right": (3, 8), "bottom": (8, 4), "bottom-left": (12, 4), "bottom-right": (12, 4)}.items():
            Image.new("RGB", taille, FOND).save(sortie / f"{nom}-{etat}.png")


def theme(nom, h, coin, **regles):
    sortie = THEMES / nom / "xfwm4"
    sortie.mkdir(parents=True, exist_ok=True)
    valeurs = dict(active_text_color=ENCRE, inactive_text_color=PALE, title_shadow_active="false", title_shadow_inactive="false",
                   full_width_title="true", title_horizontal_offset=0, title_vertical_offset_active=0, title_vertical_offset_inactive=0,
                   button_offset=4, button_spacing=0, maximized_offset=4, show_app_icon="false") | regles
    (sortie / "themerc").write_text("# Fenêtres Pixel OS. Les images viennent de bureau/sources/fenetres.py.\n" + "".join(f"{k}={v}\n" for k, v in valeurs.items()))
    bords(sortie, h, coin)
    return sortie


NOMS = ("close", "hide", "maximize", "maximize-toggled")
# Fond des fenêtres, texte, texte inactif, rond derrière un bouton, survol, appui, bouton éteint (façon Mac)
TEINTES = {"": ("#F3F5F8", "#2A323C", "#8B96A2", "#E3E8ED", "#DCE2E8", "#C8D0D9", "#CBD3DB"),
           "-Sombre": ("#232D38", "#E9EDF1", "#8794A1", "#33404E", "#3A4756", "#4A5868", "#4A5868")}
for suffixe, (FOND, ENCRE, PALE, ROND, SURVOL, APPUI, ETEINT) in TEINTES.items():
    s = theme("Pixel-OS" + suffixe, 42, 12)
    for nom in NOMS:
        bouton(s, nom, "active", 36, 42, ENCRE, 4.6, ROND)
        bouton(s, nom, "inactive", 36, 42, PALE, 4.6)
        survol, appui, trait = ("#EF6F6C", "#D9534F", "#FFFFFF") if nom == "close" else (SURVOL, APPUI, ENCRE)
        bouton(s, nom, "prelight", 36, 42, trait, 4.6, survol)
        bouton(s, nom, "pressed", 36, 42, trait, 4.6, appui)

    # Windows 10 et 11 : les mêmes boutons pleins ; en 11, picom arrondit la fenêtre et la barre de titre est plus haute
    for nom_theme, h, trait_b in (("Pixel-OS-Windows", 32, 4.6), ("Pixel-OS-Windows11", 36, 4.8)):
        s = theme(nom_theme + suffixe, h, 10, button_offset=0, maximized_offset=0, title_horizontal_offset=4)
        for nom in NOMS:
            bouton(s, nom, "active", 46, h, ENCRE, trait_b)
            bouton(s, nom, "inactive", 46, h, PALE, trait_b)
            survol, appui, trait = ("#E0434B", "#EF6F6C", "#FFFFFF") if nom == "close" else (SURVOL, APPUI, ENCRE)
            bouton(s, nom, "prelight", 46, h, trait, trait_b, carre=survol)
            bouton(s, nom, "pressed", 46, h, trait, trait_b, carre=appui)

    s = theme("Pixel-OS-Mac" + suffixe, 38, 10, button_offset=12, maximized_offset=12)
    for nom, couleur in zip(NOMS, ("#EF6F6C", "#F5BF4F", "#2FC4AC", "#2FC4AC")):
        bouton(s, nom, "active", 24, 38, None, 3, couleur, 7.5)
        bouton(s, nom, "inactive", 24, 38, None, 3, ETEINT, 7.5)
        bouton(s, nom, "prelight", 24, 38, "#3B2A2A", 3, couleur, 7.5)
        bouton(s, nom, "pressed", 24, 38, "#3B2A2A", 3, "#B2BCC6", 7.5)
