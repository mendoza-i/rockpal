"""Shared tools for the RockPal artwork: materials, shapes, lights and camera, on top of Blender's Python module."""
import bpy, sys, math, json, os, random
from mathutils import Vector, noise, Matrix
from bpy_extras.object_utils import world_to_camera_view

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------- small helpers ----------
def reset(w, h, samples=96, transparent=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e: print("denoiser", e); s.cycles.use_denoising = False
    s.cycles.max_bounces = 8
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.film_transparent = transparent
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    return s

class Mat:
    """Tiny wrapper so a material reads like a recipe."""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.t = self.m.node_tree; self.n = self.t.nodes; self.l = self.t.links
        self.b = next(x for x in self.n if x.type == "BSDF_PRINCIPLED")
        self.out = next(x for x in self.n if x.type == "OUTPUT_MATERIAL")
        tc = self.n.new("ShaderNodeTexCoord"); self.co = tc.outputs["Object"]
    def node(self, kind, **kw):
        n = self.n.new(kind)
        for k, v in kw.items():
            if k.startswith("_"): setattr(n, k[1:], v)
            else: self.set(n.inputs[k], v)
        return n
    def set(self, sock, v):
        if hasattr(v, "is_output") or isinstance(v, bpy.types.NodeSocket): self.l.new(v, sock)
        else: sock.default_value = v
    def noise(self, scale, detail=6, rough=.55, dist=0, vec=None):
        return self.node("ShaderNodeTexNoise", Vector=vec or self.co, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist).outputs[0]
    def noisecol(self, scale, detail=3):
        return self.node("ShaderNodeTexNoise", Vector=self.co, Scale=scale, Detail=detail).outputs[1]
    def voro(self, scale, feature="F1", vec=None, rnd=1.0):
        return self.node("ShaderNodeTexVoronoi", Vector=vec or self.co, Scale=scale, Randomness=rnd, _feature=feature)
    def ramp(self, fac, stops, interp="LINEAR"):
        r = self.node("ShaderNodeValToRGB", Fac=fac); e = r.color_ramp.elements
        r.color_ramp.interpolation = interp
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = c if len(c) == 4 else (*c, 1)
        return r.outputs[0]
    def mix(self, fac, a, b, mode="MIX"):
        n = self.n.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
        self.set(n.inputs[0], fac); self.set(n.inputs[6], a); self.set(n.inputs[7], b); return n.outputs[2]
    def math(self, op, a, b=0.0):
        n = self.n.new("ShaderNodeMath"); n.operation = op
        self.set(n.inputs[0], a); self.set(n.inputs[1], b); return n.outputs[0]
    def bump(self, height, strength=.3, distance=.02, normal=None):
        n = self.node("ShaderNodeBump", Strength=strength, Distance=distance, Height=height)
        if normal: self.set(n.inputs["Normal"], normal)
        return n.outputs[0]
    def p(self, **kw):
        for k, v in kw.items(): self.set(self.b.inputs[k.replace("_", " ")], v)
        return self.m

def rgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

# ---------- materials ----------
def granite():
    m = Mat("granite")
    base = m.ramp(m.noise(2.2, 8, .6), [(.3, rgb("#7d7f86")), (.55, rgb("#a3a4a8")), (.75, rgb("#bdbab6"))])
    v = m.voro(66); cell = m.node("ShaderNodeSeparateColor", Color=v.outputs["Color"])
    grain = m.ramp(cell.outputs[0], [(0, rgb("#5c5e66")), (.35, rgb("#94959a")), (.7, rgb("#c4c1bd")), (1, rgb("#e6e2dd"))])
    c = m.mix(.55, base, grain)
    dark = m.ramp(m.noise(34, 4, .7), [(.60, (0, 0, 0)), (.66, (1, 1, 1))])
    c = m.mix(dark, c, rgb("#2d2e33"))
    pink = m.ramp(m.noise(17, 3, .6), [(.62, (0, 0, 0)), (.70, (.6, .6, .6))])
    c = m.mix(pink, c, rgb("#c9a99c"))
    pits = m.ramp(m.noise(26, 6, .65), [(.30, (0, 0, 0)), (.42, (1, 1, 1))])
    n = m.bump(pits, .55, .018); n = m.bump(m.noise(95, 4, .7), .35, .008, n); n = m.bump(m.noise(6, 5, .6), .25, .03, n)
    return m.p(Base_Color=c, Roughness=.62, Normal=n, Specular_IOR_Level=.42)

def marble():
    m = Mat("marble")
    warp = m.mix(.33, m.co, m.noisecol(1.9, 6))
    d = m.voro(1.25, "DISTANCE_TO_EDGE", warp).outputs[0]
    d2 = m.voro(3.2, "DISTANCE_TO_EDGE", warp).outputs[0]
    patch = m.ramp(m.noise(1.6, 4), [(.46, (0, 0, 0)), (.6, (1, 1, 1))])
    v1 = m.ramp(d, [(.0, (1, 1, 1)), (.011, (1, 1, 1)), (.018, (0, 0, 0))])
    v2 = m.math("MULTIPLY", m.ramp(d2, [(.0, (1, 1, 1)), (.006, (.9, .9, .9)), (.012, (0, 0, 0))]), patch)
    vein = m.math("MAXIMUM", v1, v2)
    body = m.ramp(m.noise(3.4, 9, .65), [(.35, rgb("#0b0a0d")), (.6, rgb("#1c191d")), (.82, rgb("#3d363c"))])
    c = m.mix(vein, body, rgb("#f3cf82"))
    n = m.bump(vein, .25, .01)
    return m.p(Base_Color=c, Metallic=vein, Roughness=m.ramp(vein, [(0, (.13,)*3), (1, (.26,)*3)]), Coat_Weight=.7, Coat_Roughness=.04, Normal=n)

def quartz():
    m = Mat("quartz")
    c = m.ramp(m.noise(2.6, 7, .6, 1.2), [(.3, rgb("#b9ab9c")), (.55, rgb("#d6cabb")), (.75, rgb("#e9e0d4"))])
    sp = m.ramp(m.noise(40, 3, .6), [(.68, (0, 0, 0)), (.74, (.7, .7, .7))])
    c = m.mix(sp, c, rgb("#8f8378"))
    band = m.ramp(m.noise(1.3, 5, .5, 2.4), [(.49, (0, 0, 0)), (.515, (.55, .55, .55)), (.54, (0, 0, 0))])
    c = m.mix(band, c, rgb("#c0a78f"))
    n = m.bump(m.noise(60, 4, .6), .18, .008)
    return m.p(Base_Color=c, Roughness=.38, Normal=n, Subsurface_Weight=.12, Subsurface_Scale=.08)

def flat(name, color, rough=.5, metal=0, **kw):
    m = Mat(name); return m.p(Base_Color=rgb(color), Roughness=rough, Metallic=metal, **kw)

def felt(name, color, fuzz=.6):
    m = Mat(name)
    n = m.bump(m.noise(70, 6, .75), .6, .012)
    c = m.mix(m.noise(55, 4), rgb(color), tuple(min(1, x * 1.5 + .01) for x in rgb(color)[:3]) + (1,))
    return m.p(Base_Color=c, Roughness=.95, Normal=n, Sheen_Weight=fuzz, Sheen_Roughness=.5, Specular_IOR_Level=.1)

def velvet(name, color):
    m = Mat(name); n = m.bump(m.noise(14, 5, .6), .25, .03)
    return m.p(Base_Color=rgb(color), Roughness=.8, Normal=n, Sheen_Weight=1, Sheen_Roughness=.35, Sheen_Tint=rgb("#ffd9e2"), Specular_IOR_Level=.15)

def dome():
    m = Mat("dome"); nt = m.n
    tr = nt.new("ShaderNodeBsdfTransparent"); gl = nt.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .03
    fr = nt.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.45
    mx = nt.new("ShaderNodeMixShader"); m.l.new(fr.outputs[0], mx.inputs[0]); m.l.new(tr.outputs[0], mx.inputs[1]); m.l.new(gl.outputs[0], mx.inputs[2])
    m.l.new(mx.outputs[0], m.out.inputs[0]); return m.m

# ---------- shapes ----------
def add(mesh_op, mat, name=None, smooth=True, **kw):
    mesh_op(**kw); o = bpy.context.object
    if name: o.name = name
    if mat: o.data.materials.clear(); o.data.materials.append(mat)
    if smooth: bpy.ops.object.shade_smooth()
    return o

def stone(name, size, mat, seed, lump=.16, detail=.008, flat_bottom=.82, taper=0.0, sub=7, square=2.5):
    """A river stone: a ball, squashed, given a slow lumpy shape, then a little roughness."""
    o = add(bpy.ops.mesh.primitive_ico_sphere_add, mat, name, subdivisions=sub, radius=1)
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7)); sx, sy, sz = size
    for v in o.data.vertices:
        p = v.co.normalized()
        r = (abs(p.x) ** square + abs(p.y) ** square + abs(p.z) ** square) ** (-1 / square)
        r += lump * noise.noise(p * .95 + off) + lump * .42 * noise.noise(p * 2.1 + off * 2)
        r += detail * noise.fractal(p * 4 + off, 1, 2, 4)
        q = p * r
        if q.z < 0: q.z *= flat_bottom
        if q.y < 0: q.y *= .86
        k = 1 + taper * q.x
        v.co = Vector((q.x * sx, q.y * sy * k, q.z * sz * k))
    zmin = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices: v.co.z -= zmin
    o.data.update(); bpy.context.view_layer.update()
    return o

ROCKS = {  # size is half width, half depth, half height
    "classic": dict(size=(1.22, .98, .90), mat=granite, seed=2.3, lump=.17, square=2.22, taper=-.07, eye=(.30, .44, 1.12), tilt=0),
    "luxury":  dict(size=(1.0, .92, 1.10), mat=marble, seed=5.1, lump=.17, square=2.4, taper=.05, eye=(.27, .37, 1.42), tilt=0),
    "mini":    dict(size=(1.06, .92, .80), mat=quartz, seed=9.4, lump=.10, square=2.25, taper=.0, eye=(.32, .46, .98), tilt=0),
}

def build(kind, at=(0, 0, 0), scale=1.0):
    d = ROCKS[kind]
    o = stone(kind, d["size"], d["mat"](), d["seed"], d["lump"], taper=d["taper"], square=d["square"])
    o.scale = (scale,) * 3; o.location = at; bpy.context.view_layer.update()
    return o

def hit(o, frm, to):
    """Where a ray from one point toward another first meets the object."""
    inv = o.matrix_world.inverted(); a = inv @ Vector(frm); b = inv @ Vector(to)
    ok, loc, nor, _ = o.ray_cast(a, (b - a).normalized())
    return (o.matrix_world @ loc, (o.matrix_world.to_3x3() @ nor).normalized()) if ok else (None, None)

def eyes(o, kind, cam, pupil=None, rim=None):
    """Two craft-store googly eyes stuck on the front. Returns each eye's centre and radius on screen."""
    r, dx, z = ROCKS[kind]["eye"]; s = o.scale.x; r *= s; res = []
    white = flat("eyewhite", "#fbfaf7", .35); clear = dome(); rimm = flat("rim", rim, .2, 1) if rim else white
    for side in (-1, 1):
        target = o.matrix_world @ Vector((side * dx, 0, z))
        p, n = hit(o, cam.location, target)
        view = (cam.location - p).normalized()
        axis = (view * .94 + n * .06).normalized()
        rot = axis.to_track_quat("Z", "Y").to_euler()
        u = axis.orthogonal().normalized(); w = axis.cross(u); top = 0
        for k in range(24):
            a = k / 24 * math.tau; e = (u * math.cos(a) + w * math.sin(a)) * r * .9
            q, _ = hit(o, p + e + axis * 3, p + e - axis * 3)
            if q: top = max(top, (q - p).dot(axis))
        c = p + axis * (top * .8 + r * .10)
        depth = r * .30 + top + .06
        add(bpy.ops.mesh.primitive_cylinder_add, rimm, "eyeback", vertices=128, radius=r * (1.09 if rim else 1.0), depth=depth, location=c + axis * (r * .11 - depth / 2), rotation=rot)
        bv = bpy.context.object.modifiers.new("b", "BEVEL"); bv.width = r * .05; bv.segments = 4
        add(bpy.ops.mesh.primitive_cylinder_add, white, "eyewhite", vertices=128, radius=r * .97, depth=r * .02, location=c + axis * r * .125, rotation=rot)
        if pupil:
            up = (Vector((0, 0, 1)) - axis * axis.z).normalized(); right = up.cross(axis).normalized()
            q = c + axis * r * .16 + right * pupil[0] * r * .4 + up * pupil[1] * r * .4
            add(bpy.ops.mesh.primitive_cylinder_add, flat("pupil", "#08070a", .3), "pupil", vertices=96, radius=r * .56, depth=r * .03, location=q, rotation=rot)
        d = add(bpy.ops.mesh.primitive_uv_sphere_add, clear, "dome", segments=96, ring_count=48, radius=r * .985, location=c + axis * r * .1, rotation=rot)
        d.scale = (1, 1, .42)
        d.visible_shadow = False
        sc = bpy.context.scene; bpy.context.view_layer.update()
        a = world_to_camera_view(sc, cam, c + axis * r * .13)
        rv = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); b = world_to_camera_view(sc, cam, c + axis * r * .13 + rv * r * .95)
        res.append(dict(x=round(a.x, 5), y=round(1 - a.y, 5), r=round(b.x - a.x, 5)))
    return res

def smile(o, cam, x0, z0, w, mat, thick=.022):
    cu = bpy.data.curves.new("smile", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = thick; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); N = 25; sp.points.add(N - 1)
    for i in range(N):
        t = i / (N - 1) * 2 - 1
        p, n = hit(o, cam.location, o.matrix_world @ Vector((x0 + t * w, 0, z0 - (1 - t * t) * w * .62)))
        sp.points[i].co = (*(p + n * thick * .2), 1)
    ob = bpy.data.objects.new("smile", cu); ob.data.materials.append(mat); bpy.context.collection.objects.link(ob)

def cheek(o, cam, x, z, r, color):
    """Paints a soft round blush straight into the stone's own colour."""
    p, n = hit(o, cam.location, o.matrix_world @ Vector((x, 0, z))); p = o.matrix_world.inverted() @ p
    t = o.data.materials[0].node_tree; L = t.links; b = next(k for k in t.nodes if k.type == "BSDF_PRINCIPLED")
    co = t.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    d = t.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; L.new(co, d.inputs[0]); d.inputs[1].default_value = p
    mr = t.nodes.new("ShaderNodeMapRange"); L.new(d.outputs["Value"], mr.inputs[0])
    mr.inputs[1].default_value = r; mr.inputs[2].default_value = r * .82; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = .92
    mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0])
    L.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = rgb(color); L.new(mx.outputs[2], b.inputs["Base Color"])

def face(o, kind, cam, pupil=None):
    e = eyes(o, kind, cam, pupil, "#d99b30" if kind == "luxury" else None)
    if kind == "mini":
        smile(o, cam, 0, .62, .15, flat("ink", "#1a1216", .5), .024)
        for s in (-1, 1): cheek(o, cam, s * .74, .56, .15, "#e8637f")
    return e

# ---------- studio ----------
def light(loc, target, size, power, color="#ffffff", spread=180):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = power; l.color = rgb(color)[:3]; l.spread = math.radians(spread)
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def world(color, strength):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = rgb(color); b.inputs[1].default_value = strength

def camera(loc, target, lens=85, sensor=36):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    c.lens = lens; c.sensor_width = sensor; o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o; bpy.context.view_layer.update(); return o

def studio(bounce="#f4e9ec"):
    world(bounce, .34)
    light((-3.2, -3.4, 7), (0, 0, .9), (6, 6), 640, "#fff8f1")
    return [light((5, 2.2, 3.2), (0, .2, 1), (1.4, 5), 210, "#ffffff"), light((2.5, -7, 2.2), (0, 0, 1), (3, 3), 55, "#fff1f3")]

def catcher():
    p = add(bpy.ops.mesh.primitive_plane_add, flat("floor", "#f6b3c2", .8), "floor", size=40, smooth=False); p.is_shadow_catcher = True; return p

def spare_floor(lamps, floor):
    """These lamps light the rock but throw no shadow across the floor."""
    c = bpy.data.collections.new("nofloor"); c.objects.link(floor)
    c.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for l in lamps: l.light_linking.receiver_collection = c

# ---------- things to wear and sleep on ----------
def crown(o, x=.0, y=-.05):
    s = o.scale.x; top = o.matrix_world @ Vector((x, y, 6)); p, n = hit(o, top, top - Vector((0, 0, 1)))
    return p, n

def group_at(objs, p, n, tilt, sink=.03):
    m = Matrix.Translation(p - n * sink) @ (n * .45 + Vector((tilt, -.08, 1))).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    for ob in objs: bpy.context.view_layer.update(); ob.matrix_world = m @ ob.matrix_world

def lathe(name, pts, mat, seg=128, ripple=None):
    vs, fs = [], []
    for i, (r, z) in enumerate(pts):
        for k in range(seg):
            a = k / seg * math.tau; rr = r + (ripple(a, z, r) if ripple else 0); vs.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(len(pts) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg; fs.append((a, b, b + seg, a + seg))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o); me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    return o

def tophat():
    f = felt("tophat", "#17131a", .25); g = velvet("ribbon", "#a3163c")
    prof = [(0, .02), (.36, .02), (.60, .045), (.635, .075), (.62, .10), (.585, .095), (.42, .055), (.385, .075), (.375, .12), (.365, .35), (.375, .60), (.405, .76), (.41, .79), (.39, .81), (.36, .815), (0, .80)]
    curve = lambda a, z, r: 0
    h = lathe("hat", prof, f)
    for v in h.data.vertices:   # the brim curls up at the sides
        r = math.hypot(v.co.x, v.co.y)
        if r > .42 and v.co.z < .2: v.co.z += (r - .42) * .55 * abs(v.co.x / r) ** 2
    b = lathe("band", [(.379, .10), (.392, .11), (.386, .24), (.374, .25)], g)
    return [h, b]

def partyhat():
    m = Mat("stripes"); sep = m.node("ShaderNodeSeparateXYZ", Vector=m.co)
    ang = m.math("ARCTAN2", sep.outputs[1], sep.outputs[0]); k = m.math("ADD", m.math("MULTIPLY", ang, 4 / math.pi), m.math("MULTIPLY", sep.outputs[2], 3.2))
    fr = m.math("FRACT", k); st = m.math("GREATER_THAN", fr, .5)
    m.p(Base_Color=m.mix(st, rgb("#fffaf4"), rgb("#ef6f8c")), Roughness=.42)
    c = lathe("cone", [(.40, 0), (.41, .01), (.215, .48), (.02, .95), (0, .96)], m.m)
    pom = felt("pom", "#a3163c", .6); objs = [c]
    core = add(bpy.ops.mesh.primitive_ico_sphere_add, pom, "pom", subdivisions=5, radius=.115, location=(0, 0, .98))
    for v in core.data.vertices: v.co *= 1 + .22 * noise.noise(v.co * 60) + .12 * noise.noise(v.co * 130)
    trim = lathe("trim", [(.39, -.01), (.44, .0), (.45, .035), (.42, .07), (.38, .06)], pom, 220, lambda a, z, r: .022 * math.sin(a * 46) + .012 * math.sin(a * 91))
    return objs + [core, trim]

def beanie():
    k = Mat("knit"); sep = k.node("ShaderNodeSeparateXYZ", Vector=k.co)
    c = k.mix(k.noise(60, 4), rgb("#f2ddb4"), rgb("#d8b97e")); n = k.bump(k.noise(90, 5, .7), .5, .01)
    k.p(Base_Color=c, Roughness=.95, Normal=n, Sheen_Weight=.5, Specular_IOR_Level=.1)
    rib = lambda a, z, r: .016 * (abs(math.sin(a * 21)) - .5) * min(1, r * 3)
    pts = [(.545 * math.cos(t / 22 * math.pi / 2) ** .8, .20 + .50 * math.sin(t / 22 * math.pi / 2)) for t in range(22)] + [(.0, .70)]
    dome_ = lathe("knit", pts, k.m, 420, rib)
    cuff = lathe("cuff", [(.50, -.02), (.575, -.03), (.60, .02), (.605, .12), (.595, .20), (.565, .23), (.52, .22)], k.m, 420, lambda a, z, r: .020 * (abs(math.sin(a * 27)) - .5))
    pom = add(bpy.ops.mesh.primitive_ico_sphere_add, felt("pom2", "#a3163c", .6), "pom", subdivisions=5, radius=.17, location=(0, 0, .80))
    for v in pom.data.vertices: v.co *= 1 + .20 * noise.noise(v.co * 38) + .14 * noise.noise(v.co * 90)
    return [dome_, cuff, pom]

HATS = {"tophat": (tophat, .10, 1.0), "party": (partyhat, -.10, 1.0), "beanie": (beanie, .04, 1.18)}
def wear(o, hat):
    fn, tilt, size = HATS[hat]; objs = fn()
    for ob in objs: ob.scale = tuple(v * size for v in ob.scale); ob.location = ob.location * size
    tall = "luxury" in o.name
    p, n = crown(o, -.12 if tall else .02, -.12 if tall else -.05); group_at(objs, p, n, tilt * (.4 if tall else 1), .22 if hat == "beanie" else .04 if tall else .10); return objs

BED = .34   # how high the cushion lifts a rock
def cushion(w=1.72, d=1.42, h=.36, z=.36):
    mat = velvet("cushion", "#9c1239"); cord = flat("cord", "#e7b65a", .35, .6)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=2); top = bpy.context.object; me = top.data; me.materials.append(mat)
    def edge(u, v):   # corners reach out, sides pull in
        return u * w * (1 - .10 * (1 - v * v)), v * d * (1 - .10 * (1 - u * u))
    def puff(u, v): return h * (max(0, 1 - abs(u) ** 3.2) * max(0, 1 - abs(v) ** 3.2)) ** .5
    for vt in me.vertices:
        u, v = vt.co.x, vt.co.y; x, y = edge(u, v); zz = puff(u, v)
        dent = .30 * math.exp(-((x / .95) ** 2 + (y / .80) ** 2) ** 1.6)
        wr = .018 * noise.noise(Vector((x * 2.2, y * 2.2, 3))) + .010 * noise.noise(Vector((x * 6, y * 6, 1)))
        vt.co = Vector((x, y, z + zz - dent + wr * min(1, zz * 6)))
    for f in me.polygons: f.use_smooth = True
    bot = top.copy(); bot.data = me.copy(); bpy.context.collection.objects.link(bot)
    for vt in bot.data.vertices: pass
    for i, vt in enumerate(bot.data.vertices):
        gx, gy = i % 161, i // 161; u, v = gx / 80 - 1, gy / 80 - 1; x, y = edge(u, v); vt.co = Vector((x, y, max(0, z - puff(u, v) * 1.02)))
    cu = bpy.data.curves.new("cord", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .036; sp = cu.splines.new("POLY"); N = 400; sp.points.add(N - 1); sp.use_cyclic_u = True
    for i in range(N):
        t = i / N * 4; k = int(t); f = (t - k) * 2 - 1; u, v = [(f, -1), (1, f), (-f, 1), (-1, -f)][k]; x, y = edge(u, v); sp.points[i].co = (x, y, z, 1)
    co = bpy.data.objects.new("cord", cu); cu.materials.append(cord); bpy.context.collection.objects.link(co)
    for u in (-1, 1):
        for v in (-1, 1):
            x, y = edge(u, v)
            add(bpy.ops.mesh.primitive_uv_sphere_add, cord, "knot", radius=.075, location=(x * 1.02, y * 1.02, z - .02))
            t = lathe("tassel", [(.02, 0), (.05, -.05), (.06, -.12), (.085, -.31), (.02, -.31)], cord, 60, lambda a, zz, r: .007 * math.sin(a * 20)); t.location = (x * 1.04, y * 1.04, z - .04)

def render(name, meta=None):
    s = bpy.context.scene; s.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    if meta is not None:
        f = os.path.join(OUT, "eyes.json"); d = json.load(open(f)) if os.path.exists(f) else {}
        d[name] = meta; json.dump(d, open(f, "w"), indent=1)
    print("DONE", name, flush=True)
