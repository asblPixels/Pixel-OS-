"""Fonds en vraie 3D (Blender, moteur Cycles) : matières, lumières, logo et personnages.
Pix et Pixelle y sont des silhouettes découpées dans leur dessin officiel : elles se reflètent et font de l'ombre, sans changer de teinte.
Usage : silhouettes.py DOSSIER, puis TMP3D=DOSSIER python3 bureau/sources/studio.py [scène…]   (besoin : bpy). ECH et DIM règlent la qualité."""
import bpy, math, os, random, sys
from pathlib import Path
from mathutils import Vector
TMP = os.environ.get("TMP3D", "/tmp/r3/p")
POLICES = Path(__file__).resolve().parents[1] / "partage/fonts/truetype/pixel-os"


def lin(h, a=1):
    h = h.lstrip("#")
    return tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (a,)


def neuf(ciel="#05070c", force=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.cycles.samples = int(os.environ.get("ECH", 48)); s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03
    s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    s.cycles.max_bounces = 8; s.cycles.transmission_bounces = 8; s.cycles.transparent_max_bounces = 12; s.cycles.glossy_bounces = 4; s.cycles.diffuse_bounces = 2
    s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = (int(x) for x in os.environ.get("DIM", "2560x1440").split("x")); s.render.resolution_percentage = 100
    s.render.use_persistent_data = False
    s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    b = w.node_tree.nodes["Background"] if "Background" in w.node_tree.nodes else w.node_tree.nodes.new("ShaderNodeBackground")
    b.inputs[0].default_value = lin(ciel); b.inputs[1].default_value = force
    return s


def mat(nom, c="#ffffff", rugo=.4, metal=0, verre=0, emis=0, vernis=0, ior=1.45, sss=0, alpha=1, eclat=0, emis_c=None):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    def v(k, x):
        if k in p.inputs: p.inputs[k].default_value = x
    v("Base Color", lin(c)); v("Roughness", rugo); v("Metallic", metal); v("Transmission Weight", verre); v("IOR", ior); v("Coat Weight", vernis); v("Coat Roughness", .05)
    v("Subsurface Weight", sss); v("Subsurface Radius", (.3, .2, .15)); v("Alpha", alpha); v("Sheen Weight", eclat)
    if emis: v("Emission Color", lin(emis_c or c)); v("Emission Strength", emis)
    return m


def irise(nom, epais=420, c="#ffffff", rugo=.12, metal=1):
    m = mat(nom, c, rugo, metal, vernis=.6); p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for k, x in (("Thin Film Thickness", epais), ("Thin Film IOR", 1.7)):
        if k in p.inputs: p.inputs[k].default_value = x
    return m


def pose(o, m=None, lisse=True):
    if m: o.data.materials.append(m)
    if lisse and o.type == "MESH":
        for f in o.data.polygons: f.use_smooth = True
    return o


def bloc(x, y, z, l, p, h, m, rayon=.1, seg=5, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (l, p, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rayon:
        b = o.modifiers.new("b", "BEVEL"); b.width = rayon; b.segments = seg; b.limit_method = "NONE"
        o.modifiers.new("n", "WEIGHTED_NORMAL")
    return pose(o, m, bool(rayon))


def carre(x, y, z, l, h, ep, r, m, rot=(0, 0, 0), biseau=.06):
    """Un carré du logo : coins ronds vus de face (plan x-z), épaisseur en y."""
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = ep / 2 - biseau; c.bevel_depth = biseau; c.bevel_resolution = 6; c.resolution_u = 24
    sp = c.splines.new("POLY"); pts = []
    r = min(r, l / 2 - .001, h / 2 - .001); a, b = l / 2 - biseau, h / 2 - biseau; r = max(r - biseau, .01)
    for cx, cy, d in ((a - r, b - r, 0), (-a + r, b - r, 90), (-a + r, -b + r, 180), (a - r, -b + r, 270)):
        for k in range(17): t = math.radians(d + k * 90 / 16); pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    sp.points.add(len(pts) - 1)
    for q, (u, w) in zip(sp.points, pts): q.co = (u, w, 0, 1)
    sp.use_cyclic_u = True
    o = bpy.data.objects.new("carre", c); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi / 2 + rot[0], rot[1], rot[2]); c.materials.append(m)
    return o


def logo(x, y, z, t, m1, m2, ep=None, rot=(0, 0, 0), biseau=None):
    """Le logo, dans ses vraies proportions ; z : le bas ; t : sa hauteur."""
    e = t / 140; ep = ep or 40 * e; bi = biseau or 5 * e
    vide = bpy.data.objects.new("logo", None); bpy.context.collection.objects.link(vide); vide.location = (x, y, z)
    for cx, cz, l, h, r, m in ((-22, 48, 96, 96, 20, m1), (54, 120, 32, 40, 10, m2)):
        carre(cx * e, 0, cz * e, l * e, h * e, ep, r * e, m, biseau=bi).parent = vide
    vide.rotation_euler = rot
    return vide


def boule(x, y, z, r, m, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=seg, ring_count=seg // 2); return pose(bpy.context.object, m)
def cylindre(x, y, z, r, h, m, rot=(0, 0, 0), biseau=.03, seg=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z), rotation=rot, vertices=seg); o = bpy.context.object
    if biseau: b = o.modifiers.new("b", "BEVEL"); b.width = biseau; b.segments = 4; b.angle_limit = .8; b.limit_method = "ANGLE"; o.modifiers.new("n", "WEIGHTED_NORMAL")
    return pose(o, m)
def anneau(x, y, z, R, r, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(x, y, z), rotation=rot, major_segments=160, minor_segments=24); return pose(bpy.context.object, m)
def sol(m, z=0, t=200):
    bpy.ops.mesh.primitive_plane_add(size=t, location=(0, 0, z)); return pose(bpy.context.object, m, False)
def cyclo(m, y=8, r=4):
    """Fond de studio : le sol remonte en courbe derrière le sujet."""
    pts = [(-40, 0), (y - r, 0)] + [(y - r + r * math.sin(k * math.pi / 32), r - r * math.cos(k * math.pi / 32)) for k in range(1, 17)] + [(y, 60)]
    v = [(x, a, b) for a, b in pts for x in (-80, 80)]; f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
    me = bpy.data.meshes.new("cy"); me.from_pydata(v, [], f); o = bpy.data.objects.new("cy", me); bpy.context.collection.objects.link(o); return pose(o, m)


def aire(x, y, z, vers, t, puiss, c="#ffffff", t2=None, reflet=True):
    l = bpy.data.lights.new("a", "AREA"); l.energy = puiss; l.color = lin(c)[:3]; l.size = t; l.shape = "RECTANGLE"; l.size_y = t2 or t
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (Vector(vers) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler(); o.visible_glossy = reflet; return o


def camera(x, y, z, vers, focale=50, net=None, f=2.8):
    c = bpy.data.cameras.new("c"); c.lens = focale * .8; o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o); o.location = (x, y, z)
    o.rotation_euler = (Vector(vers) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o
    if net is not None: c.dof.use_dof = True; c.dof.focus_distance = net; c.dof.aperture_fstop = f
    return o


def texte(s, x, y, z, t, m, ep=.12, gras="Bold", ancre="CENTER", rot=(0, 0, 0), biseau=.015, espace=1):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = t; c.extrude = ep / 2; c.bevel_depth = biseau; c.bevel_resolution = 4; c.align_x = ancre; c.align_y = "BOTTOM_BASELINE"; c.space_character = espace; c.resolution_u = 16
    c.font = bpy.data.fonts.load(f"{POLICES}/Exo2-{gras}.ttf"); c.materials.append(m)
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi / 2 + rot[0], rot[1], rot[2]); return o



def perso(qui, x, y, h, z=0, tour=0):
    """Une silhouette debout, face à la caméra. Sa couleur est émise telle quelle : aucune lumière ne la change."""
    i = bpy.data.images.load(f"{TMP}/{qui}.png"); h *= 1330 / 1120; l = h * i.size[0] / i.size[1]
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z + h / 2), rotation=(math.pi / 2, 0, tour)); o = bpy.context.object; o.scale = (l, h, 1)
    m = bpy.data.materials.new("p"); m.use_nodes = True; n = m.node_tree; n.nodes.clear()
    t = n.nodes.new("ShaderNodeTexImage"); t.image = i; t.interpolation = "Cubic"; t.extension = "CLIP"
    e, tr, mi, s = (n.nodes.new(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial"))
    for a, b in ((t.outputs[0], e.inputs[0]), (t.outputs[1], mi.inputs[0]), (tr.outputs[0], mi.inputs[1]), (e.outputs[0], mi.inputs[2]), (mi.outputs[0], s.inputs[0])): n.links.new(a, b)
    o.data.materials.append(m); return o



def eau(c="#0a4a55", rugo=.03, rides=.12, taille=1.6):
    m = mat("eau", c, rugo, vernis=1); n = m.node_tree; p = next(x for x in n.nodes if x.type == "BSDF_PRINCIPLED")
    b, t = n.nodes.new("ShaderNodeBump"), n.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = taille; t.inputs["Detail"].default_value = 3; b.inputs["Strength"].default_value = rides
    co = n.nodes.new("ShaderNodeTexCoord"); n.links.new(co.outputs["Object"], t.inputs["Vector"]); n.links.new(t.outputs[0], b.inputs["Height"]); n.links.new(b.outputs[0], p.inputs["Normal"]); return m
def marbre(c1, c2, rugo=.12, taille=1.2):
    m = mat("marbre", c1, rugo, vernis=.5); n = m.node_tree; p = next(x for x in n.nodes if x.type == "BSDF_PRINCIPLED")
    t, r, co = n.nodes.new("ShaderNodeTexNoise"), n.nodes.new("ShaderNodeValToRGB"), n.nodes.new("ShaderNodeTexCoord")
    t.inputs["Scale"].default_value = taille; t.inputs["Detail"].default_value = 12; t.inputs["Distortion"].default_value = 1.6
    e = r.color_ramp.elements; e[0].position, e[1].position = .485, .515; e[0].color, e[1].color = lin(c1), lin(c1); x = e.new(.5); x.color = lin(c2)
    n.links.new(co.outputs["Object"], t.inputs["Vector"]); n.links.new(t.outputs[0], r.inputs[0]); n.links.new(r.outputs[0], p.inputs["Base Color"]); return m
def grain(m, force=.25, taille=40):
    n = m.node_tree; p = next(x for x in n.nodes if x.type == "BSDF_PRINCIPLED"); b, t, co = n.nodes.new("ShaderNodeBump"), n.nodes.new("ShaderNodeTexNoise"), n.nodes.new("ShaderNodeTexCoord")
    t.inputs["Scale"].default_value = taille; t.inputs["Detail"].default_value = 8; b.inputs["Strength"].default_value = force; n.links.new(co.outputs["Object"], t.inputs["Vector"]); n.links.new(t.outputs[0], b.inputs["Height"]); n.links.new(b.outputs[0], p.inputs["Normal"]); return m
def relief(fx, m, l=60, p=50, n=260, y0=-10):
    """Un terrain : fx(x, y) donne la hauteur."""
    v = [(-l / 2 + l * i / n, y0 + p * j / n, fx(-l / 2 + l * i / n, y0 + p * j / n)) for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new("r"); me.from_pydata(v, [], f); o = bpy.data.objects.new("r", me); bpy.context.collection.objects.link(o); return pose(o, m)
def copies(o, places):
    """Beaucoup d'objets, une seule forme en mémoire : (x, y, z, échelle, rotation z, matière ou None)."""
    for x, y, z, e, rz, m in places:
        c = o.copy(); c.location = (x, y, z); c.scale = (e if isinstance(e, tuple) else (e, e, e)); c.rotation_euler = rz if isinstance(rz, tuple) else (0, 0, rz)
        if m: c.data = o.data.copy(); c.data.materials.clear(); c.data.materials.append(m)
        bpy.context.collection.objects.link(c)
    o.hide_render = True
def tube(pts, r, m, ferme=False):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    s.use_cyclic_u = ferme; c.materials.append(m); o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); return o
def cadre(cx, cz, l, h, r, y=0):
    pts = []
    for a, b, d in ((l / 2 - r, h / 2 - r, 0), (-l / 2 + r, h / 2 - r, 90), (-l / 2 + r, -h / 2 + r, 180), (l / 2 - r, -h / 2 + r, 270)):
        for k in range(13): t = math.radians(d + k * 7.5); pts.append((cx + a + r * math.cos(t), y, cz + b + r * math.sin(t)))
    return pts
def studio3(vers=(0, 0, 1.5), f=1, chaud="#fff1e0", froid="#cfe4ff"):
    """Trois lumières de studio : principale douce, débouchage, contre-jour."""
    aire(-6, -6, 7, vers, 6, 900 * f, chaud, reflet=False); aire(7, -5, 4, vers, 6, 380 * f, froid, reflet=False); aire(0, 5, 8, vers, 7, 700 * f, "#ffffff", 3, reflet=False)

TURQ, NUIT = "#2FD3B8", "#1c2530"
S = {}
def scene(nom): return lambda f: S.setdefault(nom, f)


@scene("Verre et lumière")
def _():
    neuf("#d8c8ff", .55); cyclo(mat("s", "#c9b6ff", .5), 7, 5)
    logo(-.1, 0, .02, 3, mat("v", "#f2fffd", .03, verre=1, ior=1.38), mat("e", TURQ, .12, vernis=1), biseau=.16)
    for x, y, z, r, c in ((-3.6, 2.2, 1.1, 1.1, "#ff8fbf"), (3.9, 2.6, 1.5, 1.5, "#ffc46b"), (-1, 3.4, 2.6, .9, "#6fd6ff"), (2.6, .4, .35, .35, "#8f7bff"), (-2.5, -.6, .28, .28, "#ffc46b")): boule(x, y, z, r, mat("b" + c, c, .35, vernis=.6))
    studio3(f=1.1); camera(0, -10.5, 2.3, (0, 0, 1.45), 50, 10.4, 4)

@scene("Or et marbre")
def _():
    neuf("#0b0a0c", .4); sol(marbre("#0c0c0f", "#8a6a2c", .1)); bloc(0, 9, 5, 60, .2, 20, mat("m", "#101014", .6), 0)
    o = mat("or", "#ffc45a", .16, 1); logo(-1.9, 0, .02, 2.5, o, o); texte("Pixel OS", .55, 0, .02, 1.25, o, .3, "SemiBold", "LEFT", biseau=.03)
    for i in range(26): r = random.Random(i); bloc(r.uniform(-6, 6), r.uniform(-3, 3), .07, .13, .13, .13, o, .02, 2, (0, 0, r.uniform(0, 3)))
    aire(-1, -9, 6, (0, 0, 1), 7, 900, "#fff0d2", 3); aire(-5, -4, 6, (0, 0, 1), 3, 900, "#ffe6bd"); aire(6, 1, 4, (0, 0, 1), 2, 600, "#ffd79a", 6); aire(0, 7, 6, (0, 0, 1), 8, 500, "#ffcf80", 1); camera(.6, -11, 2.3, (.6, 0, 1.15), 50, 11, 3.5)

@scene("Chrome au crépuscule")
def _():
    neuf("#ff9a6b", .5); r = random.Random(3); sol(eau("#2a1c4a", .04, .10, .8))
    bloc(0, 40, 4, 160, .1, 14, mat("h", "#ff8a5c", 1, emis=1.1), 0); bloc(0, 39.8, 15, 160, .1, 10, mat("h2", "#6a3fa0", 1, emis=.9), 0); boule(9, 38, 5.4, 4.2, mat("sol", "#ffe3a0", 1, emis=3))
    logo(-.2, 0, .1, 3.1, mat("c", "#ffffff", .03, 1), irise("i", 480), biseau=.18); aire(-6, -6, 7, (0, 0, 1), 5, 500, "#a88bff"); aire(6, -5, 3, (0, 0, 1), 3, 300, "#ff9ad0"); camera(0, -10.5, 1.6, (0, 0, 1.7), 45)

@scene("Néon sur béton")
def _():
    neuf("#05060a", .2); mur = grain(mat("b", "#3a3f47", .8), .5, 3); bloc(0, 1.2, 5, 60, .3, 14, mur, 0); sol(eau("#07090d", .06, .08, 3))
    for x in range(-12, 13, 3): bloc(x, 1.03, 5, .035, .02, 14, mat("j", "#15181d", .9), 0)
    e = 3.1 / 140; n1, n2 = mat("n1", "#5fffe6", emis=9, emis_c="#2fe8cc"), mat("n2", "#ff8fc6", emis=9, emis_c="#ff3d98")
    tube(cadre(-22 * e, 48 * e + 1.1, 96 * e, 96 * e, 20 * e, .8), .05, n1, True); tube(cadre(54 * e, 120 * e + 1.1, 32 * e, 40 * e, 10 * e, .8), .05, n2, True)
    aire(-3, -3, 3, (-1, 1, 2), 2, 26, "#5fffe6", reflet=False); aire(3, -3, 5, (1, 1, 3), 2, 26, "#ff5faa", reflet=False); camera(0, -9.5, 1.5, (0, 0, 2.1), 42)

@scene("Mille cubes")
def _():
    neuf("#0a1420", .6); r = random.Random(5); b, t, c = mat("b", "#16283c", .3, vernis=.6), mat("t", TURQ, .3, emis=2.2), mat("c", "#e8f2f7", .25, vernis=.8)
    a = bloc(0, 0, 0, .92, .92, 2, b, .09, 3); at = bloc(0, 0, -50, .92, .92, 2, t, .09, 3); ac = bloc(0, 0, -50, .92, .92, 2, c, .09, 3); l = {a: [], at: [], ac: []}
    for x in range(-16, 17):
        for y in range(-8, 22):
            h = .55 * math.sin(x * .45) * math.cos(y * .38) + .18 * r.random(); g, p = -5 <= x <= 0 and 2 <= y <= 7, 2 <= x <= 3 and 9 <= y <= 11
            l[ac if g else at if p or r.random() < .025 else a].append((x, y, h + (1.1 if g or p else 0), 1, 0, None))
    for o, q in l.items(): copies(o, q)
    aire(-9, -5, 12, (0, 5, 0), 5, 2600, "#dbeeff", reflet=False); aire(12, 12, 8, (0, 5, 0), 6, 1500, "#2fd3b8", reflet=False); camera(5, -9, 14, (0, 4.6, 0), 42)

@scene("Lettres ballons")
def _():
    neuf("#ffe1ec", .7); cyclo(mat("s", "#ffc2d9", .55), 6, 5); x = -3.55
    for k, c in zip("PIXEL", (TURQ, "#ffb02e", "#ff5c93", "#7c6bff", "#4fb8ff")):
        texte(k, x, 0, .3, 2.5, mat(k, c, .1, vernis=1, sss=.08), .34, "Bold", biseau=.17); x += {"P": 1.45, "I": 1.35, "X": 1.75, "E": 1.6}.get(k, 0)
    r = random.Random(8)
    for i in range(16): boule(r.uniform(-6.5, 6.5), r.uniform(-1.6, 3), (q := r.uniform(.12, .4)), q, mat(f"b{i}", r.choice((TURQ, "#ffb02e", "#ff5c93", "#7c6bff", "#ffffff")), .12, vernis=1))
    studio3((0, 0, 1), 1); aire(-3, -7, 6, (0, 0, 1), 1.4, 180); camera(0, -10.5, 2.4, (0, 0, 1.25), 46, 10.5, 4)

def podium(x, y, c, r=1.9):
    cylindre(x, y, .16, r, .32, mat("p" + c, c, .3, vernis=.5), biseau=.06); cylindre(x, y, .40, r * .8, .2, mat("q" + c, "#ffffff", .3, vernis=.5), biseau=.05); return .5
def arche(x, y, l, h, m, ep=.5):
    pts = [(x - l / 2, y, 0)] + [(x - l / 2 * math.cos(t), y, h - l / 2 + l / 2 * math.sin(t)) for t in (k * math.pi / 40 for k in range(41))] + [(x + l / 2, y, 0)]; return tube(pts, ep / 2, m)

@scene("Studio Pix")
def _():
    neuf("#bff3ea", .5); cyclo(mat("s", "#4fd6c2", .55), 6, 5); z = podium(1.6, 0, "#17907c"); perso("pix", 1.6, 0, 2.9, z)
    anneau(1.6, 2.4, 2.3, 2.3, .16, mat("a", "#ffffff", .2, vernis=1)); anneau(1.6, 2.7, 2.3, 2.85, .07, mat("a2", "#ffb02e", .2, vernis=1))
    logo(-3.3, 1.2, .02, 1.9, mat("l", "#ffffff", .25, vernis=1), mat("l2", "#ffb02e", .2, vernis=1), rot=(0, 0, .35))
    for x, y, r, c in ((-1.4, -.4, .38, "#ffb02e"), (4.6, .3, .6, "#ffffff"), (-5, -.2, .5, "#17907c"), (3.9, -1.4, .24, "#ff5c93")): boule(x, y, r, r, mat("b" + c, c, .15, vernis=1))
    studio3(f=1); camera(0, -10.8, 2.3, (0, 0, 1.75), 46)

@scene("Studio Pixelle")
def _():
    neuf("#ffe3f0", .5); cyclo(mat("s", "#ff9cc4", .55), 6, 5); z = podium(1.5, 0, "#ff5c9e"); perso("pixelle", 1.5, 0, 2.9, z)
    for i, (l, c) in enumerate(((6.2, "#ffd9e8"), (5.1, "#ffffff"), (4, "#ffb0d0"))): arche(1.5, 3.2 - i * .3, l, 5.2 - i * .5, mat(f"a{i}", c, .35, vernis=.4))
    for x, y, r, c in ((-2.2, 1, .95, "#ffffff"), (-3.8, .2, .55, "#ff5c9e"), (-1.2, -1.1, .3, "#ffc46b"), (4.9, .2, .45, "#c3a6ff"), (-5.4, 1.4, 1.2, "#c3a6ff"), (4, -1.5, .22, "#ffffff")): boule(x, y, r, r, mat("b" + c + str(x), c, .12, vernis=1))
    studio3(f=1); camera(0, -10.8, 2.3, (0, 0, 1.75), 46)

@scene("Deux univers")
def _():
    neuf("#ffffff", .45); t, p = mat("t", "#25bfa8", .5), mat("p", "#ff6fa8", .5)
    bloc(-20, 0, -.5, 40, 60, 1, t, 0); bloc(20, 0, -.5, 40, 60, 1, p, 0); bloc(-20, 5, 6, 40, .5, 14, t, 0); bloc(20, 5, 6, 40, .5, 14, p, 0)
    z = podium(-1.9, 0, "#ffffff", 1.6); podium(1.9, 0, "#ffffff", 1.6); perso("pix", -1.9, 0, 2.8, z); perso("pixelle", 1.9, 0, 2.8, z)
    anneau(0, 3.4, 2.6, 2.7, .2, mat("a", "#ffffff", .15, vernis=1)); r = random.Random(2)
    for i in range(14): s = (-1) ** i; q = r.uniform(.2, .6); boule(s * r.uniform(3.6, 7), r.uniform(-.5, 3), r.uniform(.6, 5), q, mat(f"b{i}", r.choice(("#ffffff", "#ff6fa8" if s < 0 else "#25bfa8")), .12, vernis=1))
    studio3(f=.95); camera(0, -11.5, 2.4, (0, 0, 1.9), 46)

@scene("Couloir cyber")
def _():
    neuf("#02030a", .1); sol(eau("#05060f", .05, .07, 2)); r = random.Random(4); f = mat("f", "#0d1020", .35, .6)
    for i in range(16):
        y = i * 2.6; m = mat(f"n{i}", ("#22e6ff", "#ff2e97")[i % 2], emis=7); tube([(-4, y, 0), (-4, y, 4.6), (-2.7, y, 5.9), (2.7, y, 5.9), (4, y, 4.6), (4, y, 0)], .045, m)
        for s in (-1, 1): bloc(s * 4.7, y + 1.3, 3, .5, 2.3, 6.4, f, .08, 2); bloc(s * 4.42, y + 1.3, r.uniform(1, 4), .05, 1.2, .1, mat(f"p{i}{s}", ("#ffe14d", "#22e6ff", "#b14bff")[i % 3], emis=4), 0)
    bloc(0, 44, 3, 9, .1, 7, mat("fin", "#c08bff", emis=2.5), 0); perso("pix-calme", 1.5, 1.2, 2.7); aire(0, -4, 5, (0, 3, 0), 3, 60, "#8fd8ff", reflet=False); camera(-.5, -7.6, 1.7, (.1, 6, 1.9), 34)

@scene("Le portail")
def _():
    neuf("#0a0820", .3); sol(eau("#0c0a26", .04, .10, 1.4)); e = mat("p", "#ff8fd0", emis=7, emis_c="#ff4fae"); anneau(1.4, 1.2, 2.5, 2.5, .09, e); anneau(1.4, 1.3, 2.5, 2.8, .03, mat("p2", "#8fe9ff", emis=7, emis_c="#22d6ff"))
    cylindre(1.4, 1.6, 2.5, 2.42, .02, mat("v", "#7a4fe0", .4, emis=.55), (math.pi / 2, 0, 0), 0); r = random.Random(9); q = irise("i", 390)
    for i in range(40): a, R = r.uniform(0, 6.28), r.uniform(3.1, 6.5); s = r.uniform(.08, .34); bloc(1.4 + R * math.cos(a) * 1.4, r.uniform(-1, 5), max(.3, 2.5 + R * math.sin(a)), s, s, s, q, s * .15, 3, tuple(r.uniform(0, 3) for _ in range(3)))
    perso("pixelle-calme", 1.4, 0, 2.8, .02); aire(-5, -5, 5, (0, 0, 2), 3, 260, "#b0a0ff"); camera(0, -10.5, 1.7, (0, 0, 2.3), 44)

@scene("Cité de verre")
def _():
    neuf("#0c1838", .5); sol(eau("#081022", .05, .05, 1.2)); r = random.Random(12); ms = [mat(f"t{i}", c, .12, .4, vernis=1) for i, c in enumerate(("#14284e", "#1b3a66", "#101d3c"))]; lu = [mat(f"l{i}", c, emis=3.5) for i, c in enumerate(("#ffd98a", "#8fe9ff", TURQ))]
    for i in range(-9, 10):
        for j in range(7):
            if abs(i) < 2 and j < 3: continue
            x, y, h, l = i * 1.9 + r.uniform(-.2, .2), 1 + j * 2.4, r.uniform(1.4, 6.5) * (1.2 if j > 2 else .6), r.uniform(1, 1.5); bloc(x, y, h / 2, l, l, h, r.choice(ms), .05, 2)
            for k in range(int(h / .42)):
                if r.random() < .5: bloc(x + r.uniform(-.2, .2), y - l / 2 - .01, .3 + k * .42, l * r.uniform(.2, .62), .02, .07, r.choice(lu), 0)
    logo(0, 0, .05, 2.9, mat("v", "#dffcf6", .04, .9), mat("e", TURQ, emis=3.2)); aire(-8, -6, 9, (0, 0, 1), 5, 900, "#9fc4ff"); aire(8, 20, 9, (0, 3, 2), 9, 2600, "#ff8a6b", reflet=False); camera(0, -10.5, 2.2, (0, 0, 2.1), 42)

def cubes_eau(x, y, z, m, dx=-2.4, h=.95, dz=-1.55, n=70, graine=5):
    r = random.Random(graine)
    for i in range(n):
        t = i / n; s = r.uniform(.05, .11) * (1 + .35 * t); w = .015 + .14 * t; bloc(x + dx * t + r.uniform(-w, w), y + r.uniform(-w, w) - .5 * t, z + h * t * 1.1 + (dz - h * 1.1) * t * t + r.uniform(-w, w), s, s, s, r.choice(m), s * .18, 2, tuple(r.uniform(0, 3) for _ in range(3)))
    for i in range(26): a, R, s = r.uniform(0, 6.28), r.uniform(.05, .55), r.uniform(.04, .09); bloc(x + dx + R * math.cos(a), y - .5 + R * math.sin(a) * .6, z + dz + r.uniform(0, .4), s, s, s, r.choice(m), s * .18, 2, tuple(r.uniform(0, 3) for _ in range(3)))

@scene("Fontaine Manneken-Pix")
def _():
    neuf("#cfe0ff", .45); p = grain(mat("p", "#d9c6a0", .75), .28, 6); f = grain(mat("f", "#b89f74", .8), .3, 6); r = random.Random(6)
    for j in range(13):
        for i in range(-7, 8):
            x, z = i * 1.5 + (j % 2) * .75, .3 + j * .62
            if not (abs(x - 1.5) < 2.5 and z < 3.7) and math.hypot(x - 1.5, max(0, z - 3.4)) > 2.45: bloc(x, 2.2, z, 1.44, .7 + r.uniform(-.06, .06), .57, p, .05, 2)
    bloc(1.5, 3.6, 4, 9, .3, 9, f, 0); arche(1.5, 1.85, 4.5, 5.7, p, .5); bloc(1.5, 1.6, 6, .7, .8, .8, p, .08)
    cylindre(1.5, 1.1, .75, 1.05, 1.5, p); cylindre(1.5, 1.1, 1.55, 1.3, .2, p); cylindre(1.2, -.2, .32, 3.4, .75, p, biseau=.1); cylindre(1.2, -.2, .66, 3.1, .12, mat("fe", "#55c8d8", .06, vernis=1), biseau=0); sol(f)
    perso("manneken", 1.5, .9, 2.35, 1.65); cubes_eau(1.55, .75, 2.42, [mat(f"c{i}", c, .1, vernis=1, emis=e) for i, (c, e) in enumerate(((TURQ, .5), ("#8ff3ff", .4), ("#ffffff", .3), ("#4fb8ff", .4)))])
    aire(-7, -6, 8, (1, 1, 2), 3, 1500, "#ffdfae", reflet=False); aire(6, -6, 4, (1, 0, 2), 5, 300, "#bcd4ff", reflet=False); aire(1.5, 0, 6.6, (1.5, 2, 2.5), 1.5, 90, "#ffe0b0", reflet=False); camera(-.6, -10.5, 2.9, (0, 0, 2.55), 42)

@scene("Pandas roux")
def _():
    neuf("#d9f2d0", .75); r = random.Random(15); herbe = grain(mat("h", "#6fae54", .9), .5, 5); relief(lambda x, y: .18 * math.sin(x * .7) * math.cos(y * .5) * min(1, max(0, y - 3) / 3) + max(0, y - 9) * .22, herbe, 50, 44, 160, -9)
    vs = [mat(f"b{i}", c, .35, vernis=.4) for i, c in enumerate(("#6aa84a", "#86bf5c", "#4f8f3c", "#9ccf6e"))]; fe = [mat(f"f{i}", c, .5) for i, c in enumerate(("#7cc251", "#5fa83f", "#a5dc74"))]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, -40), segments=12, ring_count=8); fl = bpy.context.object; fl.scale = (.34, .07, .015); fls = {0: [], 1: [], 2: []}
    for i in range(74):
        x, y = r.uniform(-9.5, 9.5), r.uniform(2.4, 13); q = r.uniform(.07, .16)
        if abs(x - .6) < 3 and y < 5.6: continue
        cylindre(x, y, 4.5, q, 10, vs[i % 4], (r.uniform(-.05, .05), r.uniform(-.05, .05), 0), 0, 20)
        for k in range(14): anneau(x, y, .4 + k * .68, q * 1.02, .014, vs[(i + 1) % 4], (0, 0, 0)) if i % 3 == 0 and k < 8 else None
        for k in range(16): a = r.uniform(0, 6.28); fls[r.randrange(3)].append((x + .4 * math.cos(a), y + .4 * math.sin(a), r.uniform(2, 7.5), (.34 * r.uniform(.8, 1.4), .07, .015), (r.uniform(-.4, .4), r.uniform(.2, .9), a), None))
    for k, q in fls.items():
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(0, 0, -40), segments=12, ring_count=8); copies(pose(bpy.context.object, fe[k]), q)
    fl.hide_render = True
    rg, tu, cr = mat("rg", "#c23a2b", .3, vernis=.7), mat("tu", "#3f5a63", .35, vernis=.6), mat("cr", "#fff0d8", .7)   # la porte de lune d'un jardin chinois
    anneau(.6, 3.6, 2.15, 2.55, .24, rg); bloc(-4, 3.7, 1.7, 4.4, .4, 3.6, cr, .05); bloc(5.2, 3.7, 1.7, 4.4, .4, 3.6, cr, .05); bloc(.6, 3.7, 5.1, 13.6, .9, .22, tu, .08)
    for i in range(46): cylindre(-6.1 + i * .3, 3.62, 5.28, .1, 1.15, tu, (1.25, 0, 0), .02, 16)
    for x in (-3.4, 4.6):
        boule(x, 1.9, 3.7, .42, mat("la", "#ff6a3d", .4, emis=1.6)).scale = (1, 1, .82); cylindre(x, 1.9, 4.06, .2, .1, mat("or", "#e8b23f", .3, .8)); cylindre(x, 1.9, 3.34, .2, .1, mat("or2", "#e8b23f", .3, .8)); tube([(x, 1.9, 4.1), (x, 1.9, 9)], .012, mat("fil", "#3a2a20", .6)); tube([(x, 1.9, 3.3), (x, 1.9, 2.85)], .035, rg)
    for i in range(9): x = r.choice((-1, 1)) * r.uniform(2.9, 6) + .4; s = r.uniform(.18, .5); o = boule(x, r.uniform(-1.6, 1.4), s * .35, s, grain(mat(f"pi{i}", "#8d958c", .8), .4, 4)); o.scale = (1.3, 1, .7)
    perso("panda-pix", -1.05, .1, 2.75, .01); perso("panda-pixelle", 2.15, .1, 2.75, .01)
    for i in range(24): s = r.uniform(.02, .05); boule(r.uniform(-6, 6), r.uniform(-4, 2), r.uniform(.4, 4.6), s, mat(f"l{i}", "#fff2b8", emis=5), 12)
    aire(-8, -5, 10, (0, 2, 1), 3, 2300, "#ffe2a8", reflet=False); aire(7, -7, 5, (0, 1, 1), 6, 420, "#cfe6ff", reflet=False); aire(2, 11, 9, (0, 2, 2), 6, 1500, "#fff3c4", reflet=False); camera(.5, -10.2, 2.1, (.5, 1, 2.05), 42, 10.3, 2.2)

@scene("Mer de perles")
def _():
    neuf("#eef0ff", .7); r = random.Random(7); C = ("#ffd3e6", "#d6ccff", "#c6efff", "#c9f7e6", "#fff0c8", "#ffffff"); b = [pose(boule(0, 0, -30, 1, None, 40), mat(f"m{i}", c, .12, vernis=1, sss=.05)) for i, c in enumerate(C)]; l = [[] for _ in C]
    for i in range(1500): x, y, s = r.uniform(-11, 11), r.uniform(-7, 14), r.choice((.22, .32, .45, .62)); l[r.randrange(6)].append((x, y, s * .5 + .35 * math.sin(x * .6 + y * .4) - .2, s, 0, None))
    for o, q in zip(b, l): copies(o, q)
    logo(0, .6, .5, 2.7, mat("g", "#ffffff", .12, vernis=1), mat("t", TURQ, .1, vernis=1), biseau=.16); sol(mat("s", "#e6dcff", .6), -.6); studio3(f=1.3); camera(0, -10.5, 4, (0, .6, 1.3), 46, 11, 2.8)

@scene("Pralines")
def _():
    neuf("#ffe7cc", .3); cyclo(mat("s", "#6b3a22", .45, vernis=.3), 7, 5); r = random.Random(11); ch = [mat(f"c{i}", c, .22, vernis=.7, sss=.03) for i, c in enumerate(("#3a1a0e", "#5c2d17", "#8a4d2a", "#f3dfc0"))]; o = mat("or", "#ffc45a", .22, 1)
    logo(-.2, .3, .02, 2.7, ch[1], ch[3], biseau=.17)
    for i in range(34):
        x, y = r.uniform(-6.5, 6.5), r.uniform(-2.6, 4)
        if abs(x) < 2.1 and y > -1: continue
        m, s = r.choice(ch), r.uniform(.36, .6); k = i % 3
        if k == 0: bloc(x, y, s * .4, s * 1.3, s * 1.3, s * .8, m, s * .16, 5, (0, 0, r.uniform(0, 1.5)))
        elif k == 1: boule(x, y, s * .6, s * .72, m).scale = (1, 1, .82)
        else: cylindre(x, y, s * .35, s * .7, s * .7, m, biseau=s * .14)
        bloc(x, y, s * (.84 if k == 0 else 1.2 if k == 1 else .73), .13, .13, .012, o, 0, 1, (.12, .1, r.uniform(0, 3)))
    aire(-5, -4, 6, (0, 0, .6), 3, 900, "#ffe2bd"); aire(6, 0, 4, (0, 0, .6), 3, 420, "#ffc08a"); camera(0, -10, 3.6, (0, .2, 1), 46, 10.3, 2.8)

@scene("Dunes")
def _():
    neuf("#ffb98a", .8); s = grain(mat("s", "#e89a62", .85), .25, 14)
    relief(lambda x, y: 1.1 * (1 - abs(math.sin(x * .16 + .5 * math.sin(y * .13) + y * .11))) ** 1.6 * min(1, max(.12, abs(y) / 9)) + .02 * math.sin(y * 7 + 1.5 * math.sin(x * .9)), s, 70, 70, 420, -11)
    bloc(0, 58, 8, 190, .1, 34, mat("c", "#ff9f7a", 1, emis=.95), 0); boule(-9, 52, 9, 5, mat("so", "#fff0c4", 1, emis=2.6)); logo(1.2, .5, .02, 3.3, mat("m", "#16202b", .12, .5, vernis=1), mat("t", TURQ, .2, emis=1.6))
    aire(-11, 9, 7, (0, 0, .5), 3, 3200, "#ffc98a", reflet=False); aire(6, -8, 6, (0, 0, 1), 6, 380, "#a99bff", reflet=False); camera(0, -11, 1.9, (0, 0, 1.8), 42)

@scene("Cristaux")
def _():
    neuf("#0a1230", .5); sol(eau("#0c1f3f", .06, .12, 2.5)); r = random.Random(18); m = [mat(f"g{i}", c, .04, verre=.85, ior=1.4, emis=.22) for i, c in enumerate(("#7fe8ff", "#a48bff", "#5fffe0"))]
    for i in range(34):
        x, y = r.uniform(-7, 7), r.uniform(-.5, 6)
        if abs(x) < 2.2 and y < 1.8: continue
        h, q = r.uniform(1, 4.4), r.uniform(.2, .55); bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=q, depth=h, location=(x, y, h * .42), rotation=(r.uniform(-.35, .35), r.uniform(-.4, .4), 0)); o = pose(bpy.context.object, r.choice(m), False)
        for v in o.data.vertices:
            if v.co.z > 0: v.co.x *= .3; v.co.y *= .3
    logo(0, 0, .05, 2.9, mat("l", "#eafcff", .08, .2, vernis=1), mat("t", TURQ, emis=3)); aire(-6, 6, 6, (0, 0, 1), 4, 1100, "#8b7bff"); aire(6, 5, 5, (0, 0, 1), 4, 1100, "#36e0ff"); aire(0, -7, 6, (0, 0, 1), 5, 330, "#dfeaff", reflet=False); camera(0, -10.5, 2, (0, 0, 1.75), 45)

@scene("Monolithe")
def _():
    neuf("#000000", 0); sol(mat("s", "#0b0c0f", .28, vernis=.2)); logo(0, 0, .02, 3, mat("n", "#0d1015", .22, .3, vernis=.6), mat("t", TURQ, .3, emis=2.4)); aire(-4.5, 3.5, 5, (0, 0, 1.4), .8, 420, "#cfe6ff", 5); aire(4.5, 3.5, 5, (0, 0, 1.4), .8, 300, "#7fffe6", 5); aire(0, -2, 8, (0, 0, 0), 2, 40, reflet=False); camera(0, -11.5, 1.7, (0, 0, 1.6), 50)

@scene("Satin belge")
def _():
    neuf("#ffffff", .5)
    for i, c in enumerate(("#131318", "#ffcf1f", "#e0263c")):
        x0 = -9 + i * 6; n = 220; v, f = [], []
        for j in range(91):
            for k in range(n + 1):
                x, z = x0 + 6 * j / 90, -3 + 10 * k / n; v.append((x, .55 * math.sin(x * .75 + z * .35) + .28 * math.sin(x * 1.7 - z * .8) + .1 * math.sin(z * 2.2 + x), z))
        for j in range(90):
            for k in range(n): a = j * (n + 1) + k; f.append((a, a + n + 1, a + n + 2, a + 1))
        me = bpy.data.meshes.new("d"); me.from_pydata(v, [], f); o = bpy.data.objects.new("d", me); bpy.context.collection.objects.link(o); pose(o, mat(f"s{i}", c, .33, vernis=.25, eclat=.5))
    logo(0, -1.7, .7, 2.6, mat("w", "#ffffff", .1, .9), mat("t", TURQ, .12, vernis=1), biseau=.14); aire(-7, -6, 7, (0, 0, 2), 3, 1100, "#fff3df"); aire(7, -6, 1, (0, 0, 2), 3, 420, "#dfe9ff"); camera(0, -10.5, 2, (0, 0, 2), 42)


if __name__ == "__main__":
    ou = os.environ.get("SORTIE", TMP)
    for nom in sys.argv[1:] or S:
        S[nom](); s = bpy.context.scene; s.render.filepath = f"{ou}/{nom}.png"; bpy.ops.render.render(write_still=True); print("FINI", nom, flush=True)
