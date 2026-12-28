"""The rocks' tiny house. Builds the room, then paints the light of six different hours onto it.
python3 house.py look 12      a quick picture of one hour
python3 house.py bake 2048 28 every hour, ready for the page"""
import sys, os, math, json, io, base64, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from friends import *
W, D, H = 4.1, 3.5, 5.0      # half width, half depth, wall height

def M(name, color, rough=.6, glow=0, **kw):
    m = Mat(name); m.p(Base_Color=rgb(color), Roughness=rough, **kw)
    if glow: m.b.inputs["Emission Color"].default_value = rgb(color); m.b.inputs["Emission Strength"].default_value = glow
    return m.m
def box(size, loc, mat, r=.06, rot=(0, 0, 0), seg=4):
    o = add(bpy.ops.mesh.primitive_cube_add, mat, "b", smooth=False, size=1, location=loc, rotation=rot); o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if r: b = o.modifiers.new("b", "BEVEL"); b.width = min(r, min(size) * .49); b.segments = seg; bpy.ops.object.modifier_apply(modifier="b"); bpy.ops.object.shade_smooth()
    try: o.data.shade_auto_smooth if False else None
    except Exception: pass
    return o
def rod(r, h, loc, mat, rot=(0, 0, 0), v=32, r2=None):
    o = add(bpy.ops.mesh.primitive_cone_add, mat, "r", vertices=v, radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, rotation=rot); return o
def orb(r, loc, mat, scale=(1, 1, 1), seg=24, rot=(0, 0, 0)): o = ball("o", r, loc, scale, seg, rot); o.data.materials.append(mat); return o
def turn(pts, loc, mat, seg=48, ripple=None): o = lathe("l", pts, mat, seg, ripple); o.location = loc; return o
def slab(pts, z0, z1, mat, loc=(0, 0, 0), rot=(0, 0, 0), r=.03, name="s"):
    """An outline given thickness, with soft edges."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for q, (x, y) in zip(sp.points, pts): q.co = (x, y, 0, 1)
    cu.extrude = max(.001, (z1 - z0) / 2 - r); cu.bevel_depth = r; cu.bevel_resolution = 3; o = bpy.data.objects.new(name, cu); cu.materials.append(mat); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.delta_location = (0, 0, 0); bpy.context.view_layer.update(); bpy.context.view_layer.objects.active = o; [x.select_set(x == o) for x in bpy.context.scene.objects]; bpy.ops.object.convert(target="MESH")
    return bpy.context.object
def tube(pts, r, mat, loc=(0, 0, 0)):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts): q.co = (*p, 1)
    o = bpy.data.objects.new("t", cu); cu.materials.append(mat); bpy.context.collection.objects.link(o); o.location = loc; [x.select_set(x == o) for x in bpy.context.scene.objects]; bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="MESH"); return bpy.context.object
def heart_(s):
    """A heart with its two sharp corners rounded off, so its edges can be puffy."""
    p = np.array([(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0, math.tau, 400, endpoint=False)]) * s / 16
    q = np.concatenate([p, p[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, d[-1], 120, endpoint=False); p = np.stack([np.interp(u, d, q[:, i]) for i in (0, 1)], 1)
    for _ in range(26): p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
    return [tuple(x) for x in p]

def stripes(name, a, b, axis, n):
    m = Mat(name); s = m.node("ShaderNodeSeparateXYZ", Vector=m.node("ShaderNodeNewGeometry").outputs["Position"]).outputs[axis]
    f = m.math("FRACT", m.math("MULTIPLY", s, n)); return m.p(Base_Color=m.mix(m.math("GREATER_THAN", f, .5), rgb(a), rgb(b)), Roughness=.85)
def checks(name, a, mid, b, n):
    m = Mat(name); s = m.node("ShaderNodeSeparateXYZ", Vector=m.node("ShaderNodeNewGeometry").outputs["Position"]).outputs
    f = m.math("ADD", m.math("GREATER_THAN", m.math("FRACT", m.math("MULTIPLY", s[0], n)), .5), m.math("GREATER_THAN", m.math("FRACT", m.math("MULTIPLY", s[1], n)), .5))
    return m.p(Base_Color=m.ramp(m.math("DIVIDE", f, 2), [(0, rgb(a)), (.4, rgb(mid)), (.9, rgb(b))], "CONSTANT"), Roughness=.9)
def planks():
    m = Mat("planks"); p = m.node("ShaderNodeNewGeometry").outputs["Position"]; s = m.node("ShaderNodeSeparateXYZ", Vector=p).outputs; n = m.math("MULTIPLY", s[1], 1.7)
    row = m.math("FLOOR", n); shade = m.node("ShaderNodeTexWhiteNoise", _noise_dimensions="1D", W=row).outputs[0]; gap = m.math("GREATER_THAN", m.math("ABSOLUTE", m.math("SUBTRACT", m.math("FRACT", n), .5)), .478)
    grain = m.noise(1.3, 6, .6, .5, m.node("ShaderNodeMapping", Vector=p, Scale=(1.1, 9, 9)).outputs[0]); c = m.mix(m.math("ADD", m.math("MULTIPLY", shade, .5), m.math("MULTIPLY", grain, .5)), rgb("#f0cba6"), rgb("#ffe6c8"))
    return m.p(Base_Color=m.mix(gap, c, rgb("#d9a983")), Roughness=.6)

def sit(kind, at, size, face, tag):
    """Puts a rock friend in the room and remembers where its pupils go."""
    d = FRIENDS[kind]; before = set(bpy.context.scene.objects); o = shape(kind, 5 if kind == "classic" else 4)
    front = lambda x, z: hit(o, Vector((x, -14, z)), Vector((x, 0, z)))
    o.data.materials.append(d["mat"]([(front(s * d["cheek"][0], d["cheek"][1])[0], d["cheek"][2] * 1.25) for s in (-1, 1)])); r, dx, z = d["eye"]; pupils = []; white = M("ew", "#ffffff", .4); ink = M("ink", "#2a1020", .4)
    for s in (-1, 1):
        p, n = front(s * dx, z); ax = (n * .55 + Vector((0, -1, 0)) * .45).normalized(); q = ax.to_track_quat("Z", "Y").to_euler(); p = p + ax * .012
        orb(r, p, white, (1, 1, .36), 32, q)
        if kind == "luxury": orb(r * 1.13, p, M("gold", "#f0b64a", .4), (1, 1, .24), 32, q)
        pupils.append((p, ax))
    sz, sw = d["smile"]; tube([tuple(front((i / 6 - 1) * sw, sz - (1 - (i / 6 - 1) ** 2) * sw * .72)[0]) for i in range(13)], .03, ink)
    T = Matrix.Translation(at) @ Matrix.Rotation(face, 4, "Z") @ Matrix.Scale(size, 4); bpy.context.view_layer.update()
    for ob in set(bpy.context.scene.objects) - before: ob.matrix_world = T @ ob.matrix_world
    bpy.context.view_layer.update(); R = T.to_3x3()
    return dict(name=tag, r=round(r * size, 4), pupil=d["pupil"], eyes=[dict(p=flip(T @ p), a=flip((R @ a).normalized())) for p, a in pupils])

def loosen(o):
    """Cuts every edge, so long thin rims pack tightly in the picture instead of framing empty space."""
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.split_edges(bm, edges=bm.edges[:]); bm.to_mesh(o.data); bm.free(); return o

def room():
    random.seed(3); cream, white, pink, rose, butter, lilac, sage, wood = M("cream", "#fff3e2"), M("white", "#ffffff"), M("pink", "#ffb0c4"), M("rose", "#f77f9f"), M("butter", "#ffdf94"), M("lilac", "#cfbdf5"), M("sage", "#9fcfa6"), M("wood", "#e6b58c")
    gold = M("goldp", "#edb95a", .4); info = {}; frames = []
    # the shell
    base = box((2 * W + .5, 2 * D + .5, .5), (0, 0, -.25), M("base", "#ffd3de"), .2, seg=8)
    import bmesh; bm = bmesh.new(); bm.from_mesh(base.data); bm.faces.ensure_lookup_table(); lid = max((g for g in bm.faces if g.normal.z > .9), key=lambda g: g.calc_area()); bmesh.ops.inset_individual(bm, faces=[lid], thickness=.12); bm.to_mesh(base.data); bm.free(); loosen(base)
    f = box((2 * W, 2 * D, .02), (0, 0, .008), planks(), 0)
    wall = stripes("paper", "#ffc9d6", "#ffdbe4", 0, 1.35); wall2 = stripes("paper2", "#ffc9d6", "#ffdbe4", 1, 1.35)
    loosen(box((2 * W + .5, .25, H + .25), (0, D + .125, H / 2), wall, .1))
    # left wall with an arched window cut out
    left = box((.25, 2 * D + .5, H + .25), (-W - .125, 0, H / 2), wall2, .1); wy, wz, ww, wh = -.35, 1.75, .95, 1.35
    arch = [(-ww, 0), (ww, 0)] + [(ww * math.cos(a), wh + ww * math.sin(a)) for a in [i / 24 * math.pi for i in range(25)]]
    cut = slab(arch, 0, 1.6, white, (-W - .1, wy, wz), (math.pi / 2, 0, math.pi / 2), .001); b = left.modifiers.new("w", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"; b.solver = "EXACT"; bpy.context.view_layer.objects.active = left; bpy.ops.object.modifier_apply(modifier="w"); bpy.data.objects.remove(cut); loosen(left)
    path = [(-W + .02, wy + x, wz + z) for x, z in [(-ww, 0)] + [(-ww * math.cos(a), wh + ww * math.sin(a)) for a in [i / 24 * math.pi for i in range(25)]] + [(ww, 0)]]
    tube(path, .085, white); tube([(-W - .1, wy, wz), (-W - .1, wy, wz + wh + ww)], .04, white); tube([(-W - .1, wy - ww, wz + .95), (-W - .1, wy + ww, wz + .95)], .04, white); box((.42, 2 * ww + .4, .12), (-W + .12, wy, wz - .06), white, .05)
    for s in (-1, 1):   # curtains
        N = 40; vs = []; y0 = wy + s * (ww + .32); hh = 2.95
        me = bpy.data.meshes.new("c"); rows = 14
        for j in range(rows + 1):
            t = j / rows
            for i in range(N + 1): u = i / N - .5; w_ = .62 * (1 - .42 * math.exp(-((t - .62) / .2) ** 2)); vs.append((-W + .16 + .07 * math.sin(u * 30) * (1 - .3 * t), y0 + s * (.30 * math.exp(-((t - .62) / .25) ** 2)) + u * w_, wz + wh + ww + .25 - t * hh))
        me.from_pydata(vs, [], [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(rows) for i in range(N)]); me.update(); o = bpy.data.objects.new("c", me); me.materials.append(M("cloth", "#fff7f2", .9)); bpy.context.collection.objects.link(o); [setattr(p, "use_smooth", True) for p in me.polygons]
    tube([(-W + .17, wy - ww - .75, wz + wh + ww + .27), (-W + .17, wy + ww + .75, wz + wh + ww + .27)], .045, gold); [orb(.09, (-W + .17, wy + s * (ww + .75), wz + wh + ww + .27), gold, seg=16) for s in (-1, 1)]
    box((2 * W, .08, .32), (0, D - .04, .16), white, .03); box((.08, 2 * D, .32), (-W + .04, 0, .16), white, .03)
    # rug: a scalloped round one
    rug = [((2.02 + .09 * abs(math.sin(a * 11))) * math.cos(a), (1.72 + .09 * abs(math.sin(a * 11))) * math.sin(a)) for a in [i / 330 * math.tau for i in range(330)]]
    slab(rug, 0, .07, cream, (.35, -.95, .055), r=.03); slab([(1.62 * math.cos(a), 1.34 * math.sin(a)) for a in [i / 80 * math.tau for i in range(80)]], 0, .07, checks("gingham", "#fff6f0", "#ffc2d1", "#fb93ae", 1.55), (.35, -.95, .068), r=.03)
    # bed along the back wall
    bx, by = -1.95, 2.0; box((3.5, 2.3, .34), (bx, by, .42), cream, .12); [orb(.16, (bx + a * 1.55, by + b_ * .95, .13), wood, seg=16) for a in (-1, 1) for b_ in (-1, 1)]
    box((3.3, 2.14, .42), (bx, by, .74), white, .2, seg=6)
    slab(heart_(1.22), 0, .24, rose, (bx - 1.86, by, 1.32), (math.pi / 2, 0, math.pi / 2), .09)
    for i in range(6):   # puffy quilt
        for j in range(5):
            c = (lilac, white, pink)[(i + j * 2) % 3]; o = box((.40, .50, .26), (bx - .28 + i * .375, by - .96 + j * .48, 1.0 - .03 * (i == 5)), c, .12, seg=5)
    box((2.3, .2, .62), (bx + .66, by - 1.14, .72), lilac, .1); box((.2, 2.36, .62), (bx + 1.76, by, .72), lilac, .1)
    box((.78, 1.45, .36), (bx - 1.2, by, 1.08), cream, .17, (0, -.18, 0), 6)
    mini = sit("mini", (bx - .98, by - .02, 1.14), .50, math.radians(27), "mini")
    # the main character on a cushion
    n0 = set(bpy.context.scene.objects); wardrobe_cushion(M("cush", "#ff9db8", .8), M("cushtrim", "#fff6ea")); T = Matrix.Translation((.35, -.95, .09)) @ Matrix.Scale(.80, 4)
    for ob in set(bpy.context.scene.objects) - n0: ob.matrix_world = T @ ob.matrix_world
    classic = sit("classic", (.35, -.98, .43), .80, math.radians(20), "classic")
    # vanity with a round mirror
    vx, vy = 2.75, 2.55; box((2.0, 1.15, .13), (vx, vy, 1.42), white, .05); box((1.8, .95, .36), (vx, vy + .02, 1.2), pink, .06); orb(.07, (vx, vy - .49, 1.2), gold, seg=16)
    [rod(.075, 1.05, (vx + a * .84, vy + b_ * .42, .53), white, r2=.055) for a in (-1, 1) for b_ in (-1, 1)]
    rod(.72, .09, (vx, D - .09, 2.62), gold, (math.pi / 2, 0, 0), 64); rod(.63, .1, (vx, D - .1, 2.62), M("mirror", "#dcefff", .1), (math.pi / 2, 0, 0), 64); slab(heart_(.16), 0, .1, rose, (vx, D - .12, 3.38), (math.pi / 2, 0, 0), .04)
    turn([(.001, 0), (.13, 0), (.15, .05), (.13, .2), (.05, .25), (.05, .31), (.001, .31)], (vx + .62, vy + .1, 1.49), lilac, 24); orb(.07, (vx + .62, vy + .1, 1.86), gold, seg=14); slab(heart_(.2), 0, .16, rose, (vx - .66, vy - .05, 1.56), r=.06); turn([(.001, 0), (.09, 0), (.09, .22), (.03, .30), (.001, .30)], (vx + .38, vy + .2, 1.49), butter, 24)
    turn([(.001, .56), (.40, .56), (.50, .50), (.50, .42), (.42, .36), (.12, .30), (.10, .12), (.32, .04), (.34, 0), (.001, 0)], (vx - .3, .72, 0), butter, 48, lambda a, z, r: 0)
    luxury = sit("luxury", (vx - .3, .72, .55), .56, math.radians(16), "luxury")
    # shelf with plants and books
    sx, sz = .55, 2.35; box((2.1, .55, .11), (sx, D - .28, sz), wood, .04); x = sx - .88
    for w_, h_, c in ((.15, .62, rose), (.12, .52, lilac), (.17, .66, butter), (.13, .56, pink)): box((w_, .4, h_), (x, D - .28, sz + .055 + h_ / 2), c, .03); x += w_ + .02
    turn([(.001, 0), (.16, 0), (.21, .28), (.17, .28), (.15, .22), (.001, .22)], (sx + .1, D - .28, sz + .06), white, 32)
    for k in range(9): a = k * 2.4; orb(.13, (sx + .1 + .15 * math.cos(a), D - .28 + .12 * math.sin(a), sz + .42 + .09 * (k % 3)), sage, (1, .8, 1.1), 14)
    slab([(p[0] * .24, p[1] * .24) for p in [((1 if i % 2 == 0 else .52) * math.sin(i * math.pi / 5), (1 if i % 2 == 0 else .52) * math.cos(i * math.pi / 5)) for i in range(10)]], 0, .14, M("star", "#ffd66b", .5, 0), (sx + .68, D - .28, sz + .28), (math.pi / 2, 0, .1), .05, "starlamp")
    # mushroom lamp on a little table
    tx, ty = 3.42, -2.55; turn([(.001, .92), (.52, .92), (.55, .88), (.52, .84), (.09, .80), (.07, .12), (.30, .04), (.30, 0), (.001, 0)], (tx, ty, 0), white); turn([(.001, 0), (.17, 0), (.15, .2), (.17, .42), (.001, .42)], (tx, ty, .92), cream, 32)
    cap = turn([(.001, .36), (.10, .355), (.24, .29), (.36, .16), (.42, .02), (.40, -.03), (.30, -.04), (.001, -.03)], (tx, ty, 1.32), M("cap", "#ff8fa9", .5), 48); cap.name = "cap"
    for a, q in ((.4, .25), (1.7, .22), (2.9, .28), (4.1, .2), (5.2, .27), (0, .02)): orb(.055, (tx + q * math.cos(a), ty + q * math.sin(a), 1.32 + .355 - q * q * 1.25), white, (1, 1, .5), 12)
    # tea and cake
    turn([(.001, 0), (.30, 0), (.34, .03), (.30, .035), (.001, .03)], (-1.55, -2.35, .02), white); turn([(.001, 0), (.13, 0), (.2, .2), (.17, .2), (.12, .05), (.001, .05)], (-1.55, -2.35, .05), pink, 32); tube([(-1.55 + .19 + .10 * math.sin(a), -2.35, .16 - .07 * math.cos(a)) for a in [i / 10 * math.pi for i in range(11)]], .024, pink)
    turn([(.001, 0), (.44, 0), (.48, .04), (.44, .05), (.001, .045)], (-2.55, -1.7, .02), white); turn([(.001, 0), (.30, 0), (.31, .03), (.31, .24), (.29, .27), (.001, .27)], (-2.55, -1.7, .07), cream, 40); turn([(.001, .1), (.29, .1), (.32, .06), (.32, 0), (.001, 0)], (-2.55, -1.7, .29), pink, 60, lambda a, z, r: .012 * math.sin(a * 9))
    for a in range(6): orb(.055, (-2.55 + .21 * math.cos(a * 1.047), -1.7 + .21 * math.sin(a * 1.047), .43), white, seg=12)
    turn([(.001, .19), (.05, .17), (.09, .08), (.06, .0), (.001, 0)], (-2.55, -1.7, .40), M("berry", "#ff5c7c", .4), 20)
    # a pot plant in the corner, a ball of string lights along the walls
    turn([(.001, 0), (.34, 0), (.44, .62), (.38, .62), (.34, .52), (.001, .52)], (-3.35, -2.75, 0), rose, 48)
    for k in range(13): a = k * 2.4; q = .10 + .022 * k; orb(.26, (-3.35 + q * 1.6 * math.cos(a), -2.75 + q * 1.6 * math.sin(a), 1.35 - .055 * k), sage, (.55, 1.0, .16), 16, (0, -.9 + .05 * k, a))
    bulbs = M("bulb", "#ffe9b0", .4); bulbs.name = "bulb"; line = [(x_, D - .06, 4.55 - .28 * abs(math.sin((x_ + W) * math.pi / 2.05))) for x_ in [W - .1 - i / 60 * (2 * W - .15) for i in range(61)]]; tube(line, .014, white)
    for i in range(2, 60, 4): orb(.075, (line[i][0], line[i][1] - .03, line[i][2] - .07), bulbs, seg=14)
    # frames for the old photos: the pictures themselves are added on the page, so they stay sharp
    for x_, z_, w_, h_, c in ((-3.05, 3.55, .98, .98, gold), (-1.75, 3.45, 1.12, .84, white), (-.48, 3.72, .8, .8, rose)):
        box((w_ + .2, .1, h_ + .2), (x_, D - .05, z_), c, .045); frames.append(dict(p=flip((x_, D - .108, z_)), w=w_, h=h_))
    return dict(eyes=[classic, mini, luxury], frames=frames)

def wardrobe_cushion(m1, m2):
    N = 48; w, d, h, z = 1.66, 1.34, .36, .36
    def edge(u, v): return u * w * (1 - .10 * (1 - v * v)), v * d * (1 - .10 * (1 - u * u))
    pf = lambda u, v: h * (max(0, 1 - abs(u) ** 3.2) * max(0, 1 - abs(v) ** 3.2)) ** .5
    for side in (1, -1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=N, y_subdivisions=N, size=2); o = bpy.context.object; o.data.materials.append(m1)
        for vt in o.data.vertices:
            u, v = math.copysign(abs(vt.co.x) ** .8, vt.co.x), math.copysign(abs(vt.co.y) ** .8, vt.co.y); x, y = edge(u, v); q = pf(u, v)
            vt.co = Vector((x, y, z + q - .28 * math.exp(-((x / .95) ** 2 + (y / .8) ** 2) ** 1.6))) if side > 0 else Vector((x, y, max(0, z - q * 1.02)))
        if side < 0: o.data.flip_normals()
        for f in o.data.polygons: f.use_smooth = True
    P = []
    for i in range(96): t = i / 96 * 4; k = int(t); f = (t - k) * 2 - 1; P.append(edge(*[(f, -1), (1, f), (-f, 1), (-1, -f)][k]))
    for i in range(0, 192, 3): t = i / 2; k = int(t); f = t - k; a, b = P[k], P[(k + 1) % 96]; orb(.075, (a[0] * (1 - f) + b[0] * f, a[1] * (1 - f) + b[1] * f, z), m2, seg=8)

HOURS2 = {   # sun: where it comes from, colour, strength | room light: colour, strength | lamps on?
    "06": ((-9, -5.2, 3.6), "#ffb98c", 4.2, "#ffdcd8", .74, 0), "09": ((-9, -4.0, 6.2), "#fff0da", 4.0, "#fff2f0", .92, 0), "12": ((-7, -2.0, 9.0), "#fff8e8", 4.2, "#ffffff", 1.06, 0),
    "17": ((-9, 2.2, 3.4), "#ffa066", 5.2, "#ffd0cc", .70, 0), "21": (None, None, 0, "#a598ea", .42, 1), "03": ((-8, -3.4, 6.4), "#b4c6ff", 1.5, "#7f88dc", .42, .25)}
def lamps(hour):
    for o in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
    sun, c, power, amb, a, on = HOURS2[hour]; world(amb, a)
    if sun: l = bpy.data.lights.new("sun", "SUN"); l.energy = power; l.color = rgb(c)[:3]; l.angle = .05; o = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(o); o.rotation_euler = (Vector((0, -.35 * .5, 1.6)) - Vector(sun)).to_track_quat("-Z", "Y").to_euler()
    for m in bpy.data.materials:
        k = m.name.split(".")[0]
        if k in ("cap", "bulb", "star"):
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); col = {"cap": "#ff9f8a", "bulb": "#ffdf9a", "star": "#ffc94d"}[k]; b.inputs["Emission Color"].default_value = rgb(col); b.inputs["Emission Strength"].default_value = {"cap": 1.6, "bulb": 5, "star": 2.6}[k] * on
    if on:
        for p, e, c in (((3.42, -2.55, 1.9), 60, "#ffb98a"), ((1.3, 2.7, 3.4), 26, "#ffd28a"), ((-1.5, 2.9, 4.0), 34, "#ffd9a0"), ((2.2, 2.9, 4.0), 26, "#ffd9a0")): l = bpy.data.lights.new("p", "POINT"); l.energy = e * on; l.color = rgb(c)[:3]; l.shadow_soft_size = .4; o = bpy.data.objects.new("p", l); bpy.context.collection.objects.link(o); o.location = p

def right_way_out(o):
    """Some shapes are built inside out. Each separate piece is turned so that the side people see is the front."""
    import bmesh
    from mathutils.bvhtree import BVHTree
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    me = o.data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); n = len(me.vertices)
    _, part = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False); score = np.zeros(part.max() + 1); looks = [Vector((math.sin(math.radians(a)) * 21, -math.cos(math.radians(a)) * 21, z)) for a in (3, 31, 61) for z in (4.5, 11)]
    for f in me.polygons:
        q = f.center
        for w in looks:
            d = w - q; side = 1 if d.dot(f.normal) > 0 else -1
            if tree.ray_cast(q + f.normal * side * .004, d.normalized(), d.length)[0] is None: score[part[f.vertices[0]]] += side * f.area
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bad = [f for f in bm.faces if score[part[me.polygons[f.index].vertices[0]]] < 0]; bmesh.ops.reverse_faces(bm, faces=bad); bm.to_mesh(me); bm.free(); me.update(); print("turned", len(bad), "faces right way out", flush=True)

def visible(o):
    """Which faces can a visitor ever see? The rest still cast shadows, but get no paint and are not sent to the page."""
    from mathutils.bvhtree import BVHTree
    me = o.data; tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); eyes_ = [Vector((math.sin(math.radians(a)) * 21, -math.cos(math.radians(a)) * 21, z)) for a in (3, 17, 31, 46, 61) for z in (4.5, 9.5, 14)]; keep = np.zeros(len(me.polygons), bool)
    for f in me.polygons:
        n = f.normal; c = f.center; vs = [me.vertices[i].co for i in f.vertices]; pts = [c] + [v.lerp(c, .12) for v in vs]
        if f.area > .3:   # big flat faces need more samples
            k = len(vs); pts += [vs[i].lerp(vs[j], t).lerp(c, u) for i in range(k) for j in ((i + 1) % k,) for t in (.2, .4, .6, .8) for u in (.05, .3, .6)]
        for q in pts:
            if keep[f.index]: break
            for e in eyes_:
                d = e - q
                if d.dot(n) <= 0: continue
                if tree.ray_cast(q + n * .004, d.normalized(), d.length)[0] is None: keep[f.index] = True; break
    print("visible faces:", keep.sum(), "of", len(keep), flush=True); return keep

def grab_big(o, keep):
    """The whole room in pieces of at most 65,000 points, without normals: the light is already painted on."""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); L = np.zeros(n * 3, int); me.loop_triangles.foreach_get("loops", L); V = np.zeros(n * 3, int); me.loop_triangles.foreach_get("vertices", V)
    of = np.zeros(n, int); me.loop_triangles.foreach_get("polygon_index", of); ok = np.repeat(keep[of], 3); L, V = L[ok], V[ok]; n = len(V) // 3
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); uv = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2).round(5)
    key = np.column_stack([V, uv[L]]); _, first, idx = np.unique(key, axis=0, return_index=True, return_inverse=True); idx = idx.reshape(-1, 3); P = co[V[first]]; P = np.column_stack([P[:, 0], P[:, 2], -P[:, 1]]); U = uv[L][first]; out = []; order = np.argsort(idx.min(1)); idx = idx[order]; a = 0
    while a < n:
        b = min(n, a + 21000)
        while b < n and len(np.unique(idx[a:b + 4000])) < 65000: b = min(n, b + 4000)
        u, t = np.unique(idx[a:b], return_inverse=True); d = pack(P[u], np.zeros((len(u), 3)), t.reshape(-1, 3), U[u]); d.pop("n"); out.append(d); a = b
    print("room:", len(P), "points,", n, "triangles,", len(out), "pieces", flush=True); return out

def tone(a, gain=1.0):
    """Linear light to screen colours, with soft highlights."""
    a = np.maximum(a * gain, 0); k = .76; a = np.where(a > k, k + (1 - k) * (1 - np.exp(-(a - k) / (1 - k))), a); return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)

if __name__ == "__main__":
    s = reset(1100, 900, 24, True); info = room(); print("objects", len(bpy.context.scene.objects), flush=True)
    if sys.argv[1] == "look":
        for h in sys.argv[2:]: lamps(h); cam = camera((9.5, -17.5, 9.6), (-.15, .1, 1.75), 62); s.render.filepath = os.path.join(OUT2, "look-" + h + ".png"); bpy.ops.render.render(write_still=True); print("DONE", h, flush=True)
    else:
        size, spp = int(sys.argv[2]), int(sys.argv[3]); obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.object; me = o.data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name="light"); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); right_way_out(o); me = o.data; keep = visible(o); me.uv_layers[0].data.foreach_set("uv", np.full(len(me.loops) * 2, -5.0, np.float32)); me.polygons.foreach_set("select", keep)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="FACE"); bpy.ops.object.mode_set(mode="OBJECT"); me.polygons.foreach_set("select", keep); bpy.ops.object.mode_set(mode="EDIT"); t = time.time(); bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=.0014, area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT"); print("unwrapped", len(me.vertices), "points", round(time.time() - t), "s", flush=True)
        im = bpy.data.images.new("light", size, size, float_buffer=True)
        for m in me.materials: n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n
        json.dump(dict(m=grab_big(o, keep), **info), open(os.path.join(OUT2, "house-shape.json"), "w"), separators=(",", ":")); s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.use_adaptive_sampling = False
        for h in (sys.argv[4:] or HOURS2):
            t = time.time(); lamps(h); bpy.ops.object.bake(type="COMBINED", margin=6); a = np.array(im.pixels[:], dtype=np.float32).reshape(size, size, 4)[::-1]; np.save(os.path.join(OUT2, "light-" + h + ".npy"), a[:, :, :3].astype("f2")); print("BAKED", h, round(time.time() - t), "s", flush=True)
        print("ALLBAKED")
