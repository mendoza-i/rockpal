"""The things in the box, one picture each: the empty carrier, straw, adoption papers and care guide.   python3 pieces.py [quality]"""
import sys
from carrier import *

def table(samples, aim, eye, lens=80):
    s = reset(720, 600, samples); s.render.resolution_percentage = 100; world("#fff0f2", .62)
    light((-4.2, -4.6, 8), (0, 0, .4), (6, 6), 640, "#fff8f1"); side = [light((6, 1.5, 4), (0, 0, .6), (2, 5), 130)]
    camera(eye, aim, lens); f = catcher(); spare_floor(side, f); f.data.materials.clear(); f.data.materials.append(flat("fl", "#ffe0e7", .9)); return s

def straw(samples):
    s = table(samples, (0, 0, .34), (-1.6, -8.2, 4.4)); random.seed(7)
    for n, c in enumerate(("#ffeab4", "#ffdf9c", "#fff3d4", "#f8d48a")):
        cu = bpy.data.curves.new("straw", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .013; cu.bevel_resolution = 1; cu.materials.append(M("s%d" % n, c, .7))
        for _ in range(520):
            r, a = 1.12 * math.sqrt(random.random()), random.uniform(0, math.tau); x, y = r * math.cos(a), r * math.sin(a) * .8; top = .82 * (1 - (r / 1.3) ** 2) ** .8; z = random.uniform(.04, max(.08, top)); an = a + math.pi / 2 + random.uniform(-.7, .7); le = random.uniform(.22, .5); be = random.uniform(-.9, .9); sp = cu.splines.new("POLY"); sp.points.add(7)
            for i in range(8): t = i / 7 * 2 - 1; sp.points[i].co = (x + math.cos(an + be * t) * le * t, y + math.sin(an + be * t) * le * t, max(.02, z + .10 * (1 - t * t) - .05 + .04 * math.sin(t * 4 + be * 9)), 1)
        bpy.context.collection.objects.link(bpy.data.objects.new("straw", cu))
    shoot(s, "piece-straw.png")

def sheet(samples, name, lines, seal):
    s = table(samples, (0, .1, .80), (-1.5, -8.4, 2.9)); white, berry, grey = M("w", "#fff8f2", .7), M("berry2", "#97224f", .6), M("grey", "#7d3f5b", .8)
    m = Matrix.Translation((0, 0, .84)) @ Matrix.Rotation(math.radians(-9), 4, "Z") @ Matrix.Rotation(math.radians(76), 4, "X")
    c = box((2.3, 1.7, .04), (0, 0, 0), white, .02); c.matrix_world = m
    for body, font, size, y, mat in lines: text(body, font, size, {"b": berry, "g": grey}[mat], m @ Matrix.Translation((0, y, .025)), .006)
    if seal: h = slab(heart_(.14), 0, .08, M("seal", "#ff7d9e", .4), (0, 0, 0), r=.03); h.matrix_world = m @ Matrix.Translation((.86, -.60, .03))
    prop = box((.5, .9, .04), (0, 0, 0), M("prop", "#ffb0c4", .75), .01); prop.matrix_world = Matrix.Translation((0, .42, .42)) @ Matrix.Rotation(math.radians(-9), 4, "Z") @ Matrix.Rotation(math.radians(118), 4, "X"); shoot(s, name)

if __name__ == "__main__":
    q = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    straw(q)
    sheet(q, "piece-papers.png", [("Adoption papers", "bagel.ttf", .27, .52, "b"), ("This rock now lives", "gaegu.ttf", .25, .20, "g"), ("with someone who", "gaegu.ttf", .25, -.04, "g"), ("will never walk it", "gaegu.ttf", .25, -.28, "g")], True)
    sheet(q, "piece-guide.png", [("Care guide", "bagel.ttf", .34, .46, "b"), ("1. Put it down", "gaegu.ttf", .31, .02, "g"), ("2. That was it", "gaegu.ttf", .31, -.34, "g")], False)
    scene(52, q, False, "piece-carrier.png")
