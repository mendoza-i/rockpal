"""The three rock friends and their wardrobe, sculpted in Blender and saved as small meshes with painted textures.
Run: python3 friends.py            (needs: pip install bpy numpy scipy scikit-image pillow)"""
import sys, os, json, math, base64, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from toys import pack
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT2 = os.path.join(HERE, "out")

# ---------- stone colours ----------
def blush(m, c, spots, color, soft=.55):
    """Round painted cheeks, straight into the stone."""
    for p, r in spots:
        d = m.node("ShaderNodeVectorMath", _operation="DISTANCE"); m.l.new(m.co, d.inputs[0]); d.inputs[1].default_value = p
        c = m.mix(m.ramp(m.math("DIVIDE", d.outputs["Value"], r), [(soft, (.92,) * 3), (1, (0, 0, 0))], "EASE"), c, rgb(color))
    return c

def warm_stone(spots):
    m = Mat("warm"); c = m.ramp(m.noise(1.8, 6, .55), [(.3, rgb("#aaa4aa")), (.7, rgb("#c9c3c6"))])
    v = m.voro(34); g = m.node("ShaderNodeSeparateColor", Color=v.outputs["Color"]).outputs[0]
    c = m.mix(.5, c, m.ramp(g, [(0, rgb("#7f7983")), (.35, rgb("#aba5aa")), (.7, rgb("#d6d0d1")), (1, rgb("#f7f1ee"))]))
    c = m.mix(m.ramp(m.noise(24, 4, .7), [(.60, (0, 0, 0)), (.66, (.8,) * 3)]), c, rgb("#5b5360"))
    c = m.mix(m.ramp(m.noise(13, 3, .6), [(.62, (0, 0, 0)), (.70, (.6,) * 3)]), c, rgb("#e7b6ac"))
    return m.p(Base_Color=blush(m, c, spots, "#ff8aa3"), Roughness=.8)

def sky_pebble(spots):
    m = Mat("sky"); c = m.ramp(m.noise(1.5, 6, .5), [(.3, rgb("#b5c6d3")), (.7, rgb("#d6e2ea"))])
    c = m.mix(m.ramp(m.noise(34, 5, .75), [(.55, (0, 0, 0)), (.62, (.7,) * 3)]), c, rgb("#6f879a"))
    c = m.mix(m.ramp(m.noise(60, 3, .6), [(.60, (0, 0, 0)), (.68, (.6,) * 3)]), c, rgb("#f4fafc"))
    return m.p(Base_Color=blush(m, c, spots, "#ff9a7a"), Roughness=.8)

def amethyst(spots):
    m = Mat("amethyst"); warp = m.mix(.22, m.co, m.noisecol(1.4, 5))
    sep = m.node("ShaderNodeSeparateXYZ", Vector=warp).outputs; band = m.math("ADD", m.math("MULTIPLY", sep[2], 1.5), m.math("MULTIPLY", sep[0], .55))
    c = m.ramp(m.math("FRACT", band), [(0, rgb("#b79be8")), (.30, rgb("#c9b2f1")), (.52, rgb("#dccdf8")), (.60, rgb("#f6f0ff")), (.66, rgb("#d3bff5")), (1, rgb("#b79be8"))])
    d = m.voro(1.15, "DISTANCE_TO_EDGE", m.mix(.30, m.co, m.noisecol(2.1, 6))).outputs[0]
    c = m.mix(m.ramp(d, [(0, (1, 1, 1)), (.010, (1, 1, 1)), (.018, (0, 0, 0))]), c, rgb("#e8b04e"))
    return m.p(Base_Color=blush(m, c, spots, "#f77fb0"), Roughness=.3)

# ---------- shapes: round tops, wide soft bottoms, like something you want to hold ----------
FRIENDS = {
    #          half w, d, h   wide  squash seed lump  eyes: radius, apart, height   smile: height, width   cheeks: apart, height, radius
    "classic": dict(size=(1.22, 1.02, 1.06), wide=.17, seat=.66, seed=2.3, lump=.085, eye=(.235, .43, .80), pupil=.64, smile=(.60, .15), cheek=(.80, .56, .20), mat=warm_stone),
    "mini":    dict(size=(1.22, 1.04, .92),  wide=.05, seat=.74, seed=9.4, lump=.050, eye=(.250, .55, .70), pupil=.84, smile=(.55, .13), cheek=(.86, .42, .17), mat=sky_pebble),
    "luxury":  dict(size=(1.00, .92, 1.22),  wide=.10, seat=.72, seed=5.1, lump=.085, eye=(.215, .36, 1.05), pupil=.66, smile=(.84, .12), cheek=(.66, .80, .17), mat=amethyst),
}

def shape(kind, sub=5):
    d = FRIENDS[kind]; o = add(bpy.ops.mesh.primitive_ico_sphere_add, None, kind, subdivisions=sub, radius=1); sx, sy, sz = d["size"]; off = Vector((d["seed"] * 7.3, d["seed"] * 3.1, d["seed"] * 5.7))
    for v in o.data.vertices:
        p = v.co.normalized(); r = (abs(p.x) ** 2.15 + abs(p.y) ** 2.15 + abs(p.z) ** 2.15) ** (-1 / 2.15)
        r += d["lump"] * noise.noise(p * .95 + off) + d["lump"] * .4 * noise.noise(p * 2.1 + off * 2) + .004 * noise.fractal(p * 5 + off, 1, 2, 3)
        q = p * r
        if q.z < 0: q.z = -((-q.z) ** 1.0) * d["seat"]
        k = 1 - d["wide"] * q.z; v.co = Vector((q.x * sx * k, q.y * sy * k, q.z * sz))
    z = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices: v.co.z -= z
    o.data.update(); bpy.context.view_layer.update(); return o

flip = lambda v: [round(float(v[0]), 4), round(float(v[2]), 4), round(float(-v[1]), 4)]   # Blender's up to the web's up

def grab(objs, uv=False, color=None):
    """Turns Blender objects into one small mesh. color: object name -> hex, for things painted in flat colours."""
    P, N, U, C, T = [], [], [], [], []; n0 = 0; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); M = o.matrix_world; R = M.to_3x3().inverted().transposed(); keys = {}; lay = me.uv_layers.active.data if uv else None
        cols = me.color_attributes.get("col")
        for tri in me.loop_triangles:
            ids = []
            for li, vi in zip(tri.loops, tri.vertices):
                q = tuple(round(x, 5) for x in lay[li].uv) if uv else (); key = (vi, q)
                if key not in keys:
                    keys[key] = n0 + len(keys); P.append(flip(M @ me.vertices[vi].co)); N.append(flip((R @ me.vertices[vi].normal).normalized()))
                    if uv: U.append(q)
                    if color is not None:
                        c = color.get(o.name.split(".")[0], "#ffffff"); C.append([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)] if cols is None else list(cols.data[vi].color)[:3])
                ids.append(keys[key])
            T.append(ids)
        n0 += len(keys)
    return pack(P, N, T, U if uv else None, C if color is not None else None)

def paint(o, size=1024):
    """Bakes the stone's colours into a picture."""
    bpy.context.view_layer.objects.active = o; [x.select_set(x == o) for x in bpy.context.scene.objects]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.012); bpy.ops.object.mode_set(mode="OBJECT")
    im = bpy.data.images.new("t", size, size); t = o.data.materials[0].node_tree; n = t.nodes.new("ShaderNodeTexImage"); n.image = im; t.nodes.active = n
    bpy.context.scene.cycles.samples = 4; bpy.context.scene.cycles.use_denoising = False
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=10)
    a = np.array(im.pixels[:]).reshape(size, size, 4)[::-1, :, :3]; a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
    b = io.BytesIO(); pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")); pic.save(b, "WEBP", quality=80, method=6); pic.save(os.path.join(OUT2, o.name + "-paint.png")); print(o.name, "paint", len(b.getvalue()))
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def friend(kind, spin=0):
    d = FRIENDS[kind]; o = shape(kind); cam = Vector((0, -14, .9))
    def at(x, z): return hit(o, Vector((x, -14, z)), Vector((x, 0, z)))
    cheeks = [(at(s * d["cheek"][0], d["cheek"][1])[0], d["cheek"][2] * 1.25) for s in (-1, 1)]
    o.data.materials.append(d["mat"](cheeks)); r, dx, z = d["eye"]; eyes = []
    for s in (-1, 1):
        p, n = at(s * dx, z); axis = (n * .55 + Vector((0, -1, 0)) * .45).normalized()
        # sit on the highest bit of stone under the eye
        u = axis.orthogonal().normalized(); w = axis.cross(u); top = 0
        for k in range(16):
            e = (u * math.cos(k * .3927) + w * math.sin(k * .3927)) * r * .9; q, _ = hit(o, p + e + axis * 3, p + e - axis * 3)
            if q: top = max(top, (q - p).dot(axis))
        eyes.append(dict(p=flip(p + axis * top * .7), a=flip(axis)))
    sz, sw = d["smile"]; smile = []
    for i in range(13):
        t = i / 6 - 1; p, n = at(t * sw, sz - (1 - t * t) * sw * .72); smile.append(flip(p + n * .012))
    tops = {}
    for name, x, y in (("hat", .04, -.04), ("side", .46 if kind != "luxury" else .36, -.34)):
        p, n = hit(o, Vector((x, y, 6)), Vector((x, y, 0))); tops[name] = dict(p=flip(p), n=flip(n))
    p, n = at(0, sz - .33); tops["neck"] = dict(p=flip(p), n=flip(n))
    lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]; hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
    under = []   # the underside, seen from the front, so letters know what is pressing on them
    for i in range(33):
        x = lo[0] + (hi[0] - lo[0]) * (i / 32 * .98 + .01); zs = [hit(o, Vector((x, y / 10, -3)), Vector((x, y / 10, 3)))[0] for y in range(-6, 7, 2)]; zs = [q.z for q in zs if q]; under.append(round(min(zs) if zs else hi[2] * .45, 3))
    tex = paint(o)
    return dict(m=grab([o], uv=True), tex=tex, eyes=eyes, r=r, pupil=d["pupil"], smile=smile, tops=tops, w=round(hi[0] - lo[0], 4), x0=round(lo[0], 4), h=round(hi[2], 4), under=under)

# ---------- wardrobe ----------
def ball(name, r, loc, scale=(1, 1, 1), seg=16, rot=(0, 0, 0)):
    o = add(bpy.ops.mesh.primitive_uv_sphere_add, None, name, segments=seg, ring_count=max(6, seg // 2), radius=r, location=loc, rotation=rot); o.scale = scale; return o
def pom(name, r, loc):
    o = add(bpy.ops.mesh.primitive_ico_sphere_add, None, name, subdivisions=4, radius=r, location=loc)
    for v in o.data.vertices: v.co *= 1 + .20 * noise.noise(v.co * 40) + .13 * noise.noise(v.co * 85)
    return o
def ring(name, pts, seg=96, ripple=None): return lathe(name, pts, bpy.data.materials.new("x"), seg, ripple)

def daisy(at, r, tilt, names=("petal", "yolk"), n=8, turn=0):
    m = Matrix.Translation(at) @ Vector(tilt).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4(); obs = []
    for i in range(n):
        a = i / n * math.tau + turn; q = ball(names[0], r * .42, (0, 0, 0), (1, .62, .34), 12); bpy.context.view_layer.update(); q.matrix_world = m @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r * .60, 0, 0)) @ Matrix.Rotation(-.22, 4, "Y") @ Matrix.Diagonal((1, .62, .34, 1)); obs.append(q)
    c = ball(names[1], r * .30, (0, 0, 0), (1, 1, .7), 12); bpy.context.view_layer.update(); c.matrix_world = m @ Matrix.Translation((0, 0, r * .10)) @ Matrix.Diagonal((1, 1, .7, 1)); obs.append(c); return obs

def wardrobe():
    out = {}
    # top hat
    prof = [(.36, .02), (.60, .045), (.635, .075), (.62, .10), (.585, .095), (.42, .055), (.385, .075), (.375, .12), (.365, .35), (.375, .60), (.405, .76), (.41, .79), (.39, .81), (.36, .815), (.18, .805), (.001, .80)]
    h = ring("hat", prof); b = ring("band", [(.381, .10), (.396, .11), (.390, .24), (.376, .25)])
    for v in h.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > .42 and v.co.z < .2: v.co.z += (r - .42) * .55 * abs(v.co.x / r) ** 2
    out["tophat"] = grab([h, b], color={"hat": "#4a2742", "band": "#ff8fb0"}); clear()
    # party hat, striped
    c = ring("cone", [(.40 * (1 - i / 30) + .012, i / 30 * .95) for i in range(31)], 160); at = c.data.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    for v in c.data.vertices:
        k = math.atan2(v.co.y, v.co.x) * 4 / math.pi + v.co.z * 3.2; e = min(1, max(0, (abs(k % 1 - .5) - .25) * 14 + .5)); a_, b_ = (1, .98, .95), (1, .54, .67); at.data[v.index].color = tuple(p * e + q * (1 - e) for p, q in zip(a_, b_)) + (1,)
    trim = ring("trim", [(.39, -.01), (.44, 0), (.45, .035), (.42, .07), (.38, .06)], 200, lambda a, z, r: .022 * math.sin(a * 40))
    out["party"] = grab([c, trim, pom("pom", .12, (0, 0, .98))], color={"trim": "#ffd873", "pom": "#ffd873"}); clear()
    # beanie with ears, because it can
    rib = lambda a, z, r: .015 * (abs(math.sin(a * 20)) - .5) * min(1, r * 3)
    dome_ = ring("knit", [(.545 * math.cos(t / 16 * math.pi / 2) ** .8 + .001, .20 + .48 * math.sin(t / 16 * math.pi / 2)) for t in range(17)], 200, rib)
    cuff = ring("cuff", [(.50, -.02), (.575, -.03), (.60, .02), (.605, .12), (.595, .20), (.565, .23), (.52, .22)], 200, lambda a, z, r: .020 * (abs(math.sin(a * 25)) - .5))
    ears = [ball("knit", .17, (s * .36, 0, .60), (1, .62, 1), 24) for s in (-1, 1)] + [ball("inner", .105, (s * .36, -.075, .60), (1, .5, 1), 20) for s in (-1, 1)]
    out["beanie"] = grab([dome_, cuff] + ears, color={"knit": "#ffe0a3", "cuff": "#fff1d2", "inner": "#ffb3c6"}); clear()
    # flower crown
    obs = []; R = .56
    for i in range(9):
        a = i / 9 * math.tau + .16; p = (R * math.cos(a), R * .92 * math.sin(a), .05 + .03 * math.sin(i * 2.1)); t = (math.cos(a) * .9, math.sin(a) * .9, .62)
        if i % 3 == 1: obs += daisy(p, .235, t, ("pinkpetal", "yolk"), 6, i)
        elif i % 3 == 2: obs += daisy(p, .19, t, ("lilacpetal", "yolk"), 7, i)
        else: obs += daisy(p, .22, t, ("petal", "yolk"), 8, i)
        a2 = a + .35
        for s in (-.13, .13): l = ball("leaf", .12, (R * math.cos(a2 + s * .5), R * .92 * math.sin(a2 + s * .5), .02 + s * .5), (1, .42, .25), 10, (0, s * 3, a2 + 1.2 + s * 4)); obs.append(l)
    out["flowers"] = grab(obs, color={"petal": "#ffffff", "pinkpetal": "#ff9fbb", "lilacpetal": "#cdb8f7", "yolk": "#ffc94d", "leaf": "#8fc79a"}); clear()
    # single daisy for the garden, facing up
    out["daisy"] = grab(daisy((0, 0, 0), .5, (0, 0, 1)), color={"petal": "#ffffff", "yolk": "#ffc94d"}); clear()
    # cushion with a dent in the middle
    N = 48; w, d, h, z = 1.66, 1.34, .36, .36
    def edge(u, v): return u * w * (1 - .10 * (1 - v * v)), v * d * (1 - .10 * (1 - u * u))
    puff_ = lambda u, v: h * (max(0, 1 - abs(u) ** 3.2) * max(0, 1 - abs(v) ** 3.2)) ** .5
    for side in (1, -1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=N, y_subdivisions=N, size=2); o = bpy.context.object; o.name = "cushion"
        for vt in o.data.vertices:
            u, v = math.copysign(abs(vt.co.x) ** .8, vt.co.x), math.copysign(abs(vt.co.y) ** .8, vt.co.y); x, y = edge(u, v); q = puff_(u, v)
            vt.co = Vector((x, y, z + q - .28 * math.exp(-((x / .95) ** 2 + (y / .8) ** 2) ** 1.6) + .02 * noise.noise(Vector((x * 2.2, y * 2.2, 3))) * min(1, q * 6))) if side > 0 else Vector((x, y, max(0, z - q * 1.02)))
        if side < 0: o.data.flip_normals()
        for f in o.data.polygons: f.use_smooth = True
    cord = []; pts = []
    for i in range(96):
        t = i / 96 * 4; k = int(t); f = (t - k) * 2 - 1; u, v = [(f, -1), (1, f), (-f, 1), (-1, -f)][k]; x, y = edge(u, v); pts.append((x, y))
    n = 48
    for i in range(192):   # a scalloped trim, like piped icing
        t = i / 192 * 96; k = int(t); f = t - k; a, b = pts[k], pts[(k + 1) % 96]
        if i % 3 == 0: cord.append(ball("trim", .075, (a[0] * (1 - f) + b[0] * f, a[1] * (1 - f) + b[1] * f, z), seg=8))
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    out["cushion"] = grab(obs, color={"cushion": "#ff9db8", "trim": "#fff6ea"}); clear()
    return out

def clear():
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)

if __name__ == "__main__":
    reset(64, 64, 4); data = {}
    for k in FRIENDS: data[k] = friend(k); clear(); print(k, data[k]["w"], data[k]["h"], data[k]["tops"])
    wear = wardrobe()
    for k, v in wear.items(): print(k, len(json.dumps(v)))
    json.dump(dict(friends=data, wear=wear), open(os.path.join(OUT2, "friends.json"), "w"), separators=(",", ":")); print(os.path.getsize(os.path.join(OUT2, "friends.json")))
