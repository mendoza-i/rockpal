"""The box a rock arrives in: pink card, heart-shaped air holes, straw and its papers.   python3 carrier.py [size %] [quality]
   python3 pieces.py draws the things inside it one by one."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from house import *
from mathutils import Matrix

def text(body, font, size, mat, m, depth=.004):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.font = bpy.data.fonts.load(os.path.join(HERE, font)); cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = depth
    o = bpy.data.objects.new("t", cu); cu.materials.append(mat); bpy.context.collection.objects.link(o); o.matrix_world = m; return o

def shoot(s, name): s.render.filepath = os.path.join(OUT2, name); bpy.ops.render.render(write_still=True); print("DONE", name)

def scene(pct, samples, full=True, name="carrier.png"):
    s = reset(1400, 1180, samples); s.render.resolution_percentage = pct; world("#fff0f2", .62)
    light((-4.2, -4.6, 8), (0, 0, .9), (7, 7), 760, "#fff8f1"); side = [light((6, 1.5, 4), (0, 0, 1), (2, 5), 170), light((2.5, -8, 3), (0, 0, 1), (4, 4), 90, "#fff1f3")]
    cam = camera((-2.5, -12.6, 6.6), (.04, -.42, .92), 84); f = catcher(); spare_floor(side, f); f.data.materials.clear(); f.data.materials.append(flat("fl", "#ffe0e7", .9))
    W, D, H, T = 1.72, 1.22, 1.22, .06; card_ = M("card", "#ffb0c4", .75); inside = M("in", "#ffd3de", .85); white = M("w", "#fff8f2", .7); berry = M("berry2", "#97224f", .6)
    front = box((2 * W, T, H), (0, -D, H / 2), card_, .02)
    for x in (-1.24, -.62, 0, .62, 1.24):
        h = slab(heart_(.155), 0, .5, white, (x, -D, .96), (math.pi / 2, 0, 0), .001); b = front.modifiers.new("h", "BOOLEAN"); b.object = h; b.operation = "DIFFERENCE"; b.solver = "EXACT"; h.hide_render = True; bpy.context.view_layer.objects.active = front; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(h)
    box((2 * W, T, H), (0, D, H / 2), card_, .02); [box((T, 2 * D, H), (a * W, 0, H / 2), card_, .02) for a in (-1, 1)]; box((2 * W, 2 * D, T), (0, 0, T / 2), inside, .01)
    for a_ in (-1, 1):
        a = math.radians(40); L = .92; box((L, 2 * D - .06, T), (a_ * (W + math.cos(a) * L / 2), 0, H - math.sin(a) * L / 2 + .02), inside, .02, (0, a_ * a, 0))
    a = math.radians(68); L = 1.05; box((2 * W - .06, L, T), (0, D + math.cos(a) * L / 2, H + math.sin(a) * L / 2), inside, .02, (a, 0, 0)); slab(heart_(.26), 0, .1, M("lidheart", "#ff7d9e", .5), (-1.12, D + .17, H + .56), (a, 0, 0), .045)
    face_ = Matrix.Rotation(math.pi / 2, 4, "X"); y = -D - T / 2 - .004
    text("RockPal", "bagel.ttf", .46, white, Matrix.Translation((-.22, y, .52)) @ face_, .008); text("Handle with love", "gaegu.ttf", .27, berry, Matrix.Translation((-.22, y, .19)) @ face_)
    if not full: return shoot(s, name)
    # straw, in soft party colours
    random.seed(4); cols = [M("s%d" % i, c, .7) for i, c in enumerate(("#ffe6a6", "#ffd98a", "#fff1cc", "#f6cb74"))]
    for c in cols:
        cu = bpy.data.curves.new("straw", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .017; cu.bevel_resolution = 1
        for _ in range(400):
            x, y0 = random.uniform(-W + .15, W - .15), random.uniform(-D + .12, D - .12); z = random.uniform(.3, 1.0) + .12 * ((x / W) ** 2 + (y0 / D) ** 2); an = random.uniform(0, math.tau); le = random.uniform(.18, .5); be = random.uniform(-.8, .8); sp = cu.splines.new("POLY"); sp.points.add(7)
            for i in range(8): t = i / 7 * 2 - 1; sp.points[i].co = (max(-W + .08, min(W - .08, x + math.cos(an + be * t) * le * t)), max(-D + .08, min(D - .08, y0 + math.sin(an + be * t) * le * t)), z + .13 * (1 - t * t) + .05 * math.sin(t * 4 + be * 9), 1)
        o = bpy.data.objects.new("straw", cu); cu.materials.append(c); bpy.context.collection.objects.link(o)
    # the rock, looking up at whoever opened the lid
    before = set(bpy.context.scene.objects); info = sit("classic", (0, .05, 0), .92, math.radians(-10), "c"); ink = M("ink2", "#2a1020", .15); spark = M("spark", "#ffffff", .2, 2.5); d = FRIENDS["classic"]; lean = Matrix.Translation((0, .1, .62)) @ Matrix.Rotation(math.radians(-13), 4, "X")
    for e in info["eyes"]:
        p = Vector((e["p"][0], -e["p"][2], e["p"][1])); ax = Vector((e["a"][0], -e["a"][2], e["a"][1])); r = info["r"]; q = ax.to_track_quat("Z", "Y"); up_ = (Vector((0, 0, 1)) - ax * ax.z).normalized(); right = up_.cross(ax).normalized(); c = p + ax * r * .33 + up_ * r * .15 - right * r * .10
        orb(r * d["pupil"], c, ink, (1, 1, .22), 32, q.to_euler())
        for u, v, k in ((-.30, .36, .27), (.32, -.36, .13)): orb(r * d["pupil"] * k, c + ax * r * .15 + right * u * r * d["pupil"] + up_ * v * r * d["pupil"], spark, (1, 1, .25), 16, q.to_euler())
    for ob in set(bpy.context.scene.objects) - before: bpy.context.view_layer.update(); ob.matrix_world = lean @ ob.matrix_world
    # papers
    grey = M("grey", "#7d3f5b", .8)
    def paper(w, h, loc, rx, rz, lines):
        m = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X"); c = box((w, h, .02), (0, 0, 0), white, .008); c.matrix_world = m
        for body, font, size, yy, mt in lines: text(body, font, size, mt, m @ Matrix.Translation((0, yy, .013)))
        return m
    m = paper(1.12, .86, (1.52, -1.70, .41), math.radians(74), math.radians(-14), [("Adoption papers", "bagel.ttf", .125, .27, berry), ("This rock now lives", "gaegu.ttf", .125, .09, grey), ("with someone who", "gaegu.ttf", .125, -.03, grey), ("will never walk it", "gaegu.ttf", .125, -.15, grey)])
    h = slab(heart_(.085), 0, .05, M("seal", "#ff7d9e", .4), (0, 0, 0), r=.02); h.matrix_world = m @ Matrix.Translation((.42, -.30, .015))
    paper(1.06, .72, (-1.42, -2.02, .014), 0, math.radians(15), [("Care guide", "bagel.ttf", .135, .20, berry), ("1. Put it down", "gaegu.ttf", .15, .0, grey), ("2. That was it", "gaegu.ttf", .15, -.16, grey)])
    shoot(s, name)

if __name__ == "__main__": scene(int(sys.argv[1]) if len(sys.argv) > 1 else 90, int(sys.argv[2]) if len(sys.argv) > 2 else 40)
