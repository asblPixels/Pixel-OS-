"""L'accueil des habillages Pixstyle, posé sur le bureau : Givre au centre, Obsidienne et sa grande horloge, Prisme et Windows 11 avec leurs cartes."""
import datetime
import menus
from accueil import CASE, ecran_principal, feuille, nombre_icones, perce, sous_les_fenetres
from commun import Ecran, Gdk, GLib, Gtk, boite, classe, habillage, texte
from logiciels import dessin

JOURS = 'lundi mardi mercredi jeudi vendredi samedi dimanche'.split()
MOIS = 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()

CSS = '''
.ecran.scene { background-color: transparent; }
.scene label { font-family: Geist; }
.scene .heure, .scene .jour, .scene .bonjour { color: %(encre)s; text-shadow: 0 1px 10px %(ombre)s; }
.scene .bonjour { font-size: 54px; font-weight: 300; letter-spacing: -1.5px; }
.scene .heure { font-size: 120px; font-weight: 300; letter-spacing: -5px; }
.scene.nue .bonjour { font-size: 26px; letter-spacing: 0; }
.scene .jour { font-size: 20px; font-weight: 400; }
.ecran.scene button.chercher { background-color: %(voile)s; border: 1px solid %(bord)s; border-radius: 27px; padding: 0 22px; min-height: 52px; }
.ecran.scene button.chercher:hover { background-color: %(plein)s; }
.scene .chercher label { font-size: 17px; color: %(doux)s; }
.scene .carte { background-color: %(voile)s; border: 1px solid %(bord)s; border-radius: 22px; }
.scene .carte .heure { font-size: 64px; letter-spacing: -3px; color: %(texte)s; text-shadow: none; }
.scene .carte .jour { font-size: 16px; color: %(doux)s; text-shadow: none; }
.ecran.scene .carte button { background-color: transparent; border: 0; border-radius: 12px; padding: 7px 10px; }
.ecran.scene .carte button:hover { background-color: %(voile)s; }
'''


class Scene(Ecran):
    feuille_scene = None

    def __init__(self, icones):
        super().__init__('Accueil')
        classe(self, 'scene')
        sous_les_fenetres(self)
        g, self.touchables = ecran_principal().get_geometry(), []
        zone = ecran_principal().get_workarea()
        if Scene.feuille_scene is None:
            Scene.feuille_scene = Gtk.CssProvider()
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), Scene.feuille_scene, Gtk.STYLE_PROVIDER_PRIORITY_USER + 2)
        encre, ombre = feuille(self)
        flou = Gdk.RGBA(); flou.parse(ombre); flou.alpha = 0.35
        Scene.feuille_scene.load_from_data((CSS % dict(encre=encre, ombre=flou.to_string(), texte=self.teintes['encre'], doux='#D9E1E8' if self.nuit else '#2A3742',
            **(dict(voile='rgba(13,18,25,0.62)', plein='rgba(13,18,25,0.82)', bord='rgba(255,255,255,0.20)') if self.nuit else dict(voile='rgba(255,255,255,0.62)', plein='rgba(255,255,255,0.86)', bord='rgba(255,255,255,0.90)')))).encode())
        self.bonjour, self.heure, self.jour = texte('', 'bonjour'), texte('', 'heure'), texte('', 'jour')
        style = habillage()
        chercher = classe(Gtk.Button(width_request=min(560 if style == 'givre' else 460, g.width // 2)), 'chercher')
        chercher.add(boite(False, 14, dessin('loupe', 22, '#D9E1E8' if self.nuit else '#2A3742'), texte('Une photo, une lettre, un logiciel…')))
        chercher.get_accessible().set_name('Chercher')
        chercher.connect('clicked', lambda _: menus.bascule('recherche'))
        chercher.set_margin_top(26)
        self.touchables.append(chercher)
        # Une seule fenêtre, aussi grande que son contenu : le reste du bureau garde son menu et ses icônes.
        if style == 'obsidienne':
            dedans = boite(True, 0, self.heure, self.bonjour, chercher)
            self.heure.set_xalign(1); self.bonjour.set_xalign(1); chercher.set_halign(Gtk.Align.END)
            classe(self, 'nue')
            place = lambda l, h: (zone.x + zone.width - l - 56, zone.y + zone.height - h - 44)
        elif style == 'givre':
            self.bonjour.set_xalign(.5); self.jour.set_xalign(.5)
            dedans = boite(True, 0, self.bonjour, self.jour, chercher)
            place = lambda l, h: (g.x + (g.width - l) // 2, zone.y + int(zone.height * .22))
        else:
            self.cartes = boite(True, 14, classe(boite(True, 0, self.jour, self.heure, width_request=300), 'carte'), *self.reprendre(), valign=Gtk.Align.START)
            for w in self.cartes.get_children():
                for e in w.get_children(): e.set_margin_start(20); e.set_margin_end(20)
                w.get_children()[0].set_margin_top(14); w.get_children()[-1].set_margin_bottom(16)
            dedans = Gtk.Box()
            gauche = CASE * max(1, -(-icones // max(1, (zone.height - 20) // CASE)))  # à côté des icônes du bureau
            dedans.set_size_request(zone.width - gauche - 80, -1)
            dedans.pack_start(boite(True, 0, self.bonjour, chercher, valign=Gtk.Align.START), False, False, 0); dedans.pack_end(self.cartes, False, False, 0)
            place = lambda l, h: (zone.x + gauche + 40, zone.y + 40)
        dedans.set_property('margin', 6)
        self.add(dedans)
        self.connect('size-allocate', lambda _, a: (self.move(*place(a.width, a.height)), GLib.idle_add(perce, self, self.touchables)))
        self.minute = 0
        self.connect('destroy', lambda _: self.minute and GLib.source_remove(self.minute))
        self.dis_bonjour(); self.show_all()

    def reprendre(self):
        """Les trois derniers documents ouverts."""
        docs = menus.recents(3)
        if not docs: return []
        liste = boite(True, 2, texte('Reprendre', 'nom'))
        for d in docs:
            b = Gtk.Button(child=boite(False, 12, d.vue(28), texte(d.nom, max_width_chars=26, width_chars=1, lines=1, ellipsize=2), ))
            b.get_accessible().set_name(f'Reprendre {d.nom}')
            b.connect('clicked', lambda _, d=d: d.ouvre())
            liste.pack_start(b, False, False, 0)
            self.touchables.append(b)
        return [classe(liste, 'carte')]

    def dis_bonjour(self):
        """L'heure, le jour et la salutation ; se rappelle au changement de minute."""
        t = datetime.datetime.now()
        for w, mots in ((self.bonjour, 'Bonsoir' if t.hour >= 18 or t.hour < 5 else 'Bonjour'), (self.heure, t.strftime('%H:%M')), (self.jour, f'{JOURS[t.weekday()].capitalize()} {t.day} {MOIS[t.month - 1]}')):
            if w.get_text() != mots: w.set_text(mots)
        if self.minute: GLib.source_remove(self.minute)
        def encore(): self.minute = 0; self.dis_bonjour()
        self.minute = GLib.timeout_add_seconds(61 - t.second, encore)
