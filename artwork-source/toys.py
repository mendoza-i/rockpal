"""Puffy balloon shapes: flat outlines blown up like cushions. Writes small meshes for the page."""
import numpy as np, json, base64, sys, os
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
from skimage.measure import marching_cubes

def inflate(mask, unit):
    """Height of a cushion blown up from this outline (it solves the soap-film equation)."""
    m = mask > .5; idx = -np.ones(m.shape, int); idx[m] = np.arange(m.sum()); n = m.sum(); ys, xs = np.where(m)
    rows, cols, vals = [np.arange(n)], [np.arange(n)], [np.full(n, 4.)]
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        j = idx[ys + dy, xs + dx]; ok = j >= 0; rows.append(np.where(ok)[0]); cols.append(j[ok]); vals.append(np.full(ok.sum(), -1.))
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    h = np.zeros(m.shape); h[m] = spsolve(A, np.full(n, unit * unit)); return h, m

def puff(mask, unit, step, fat=1.0):
    """mask: outline, unit: size of one pixel, step: size of one mesh cell."""
    pad = 8; mask = np.pad(nd.gaussian_filter(mask.astype(float), 1.6), pad); h, m = inflate(mask, unit)
    out = nd.distance_transform_edt(~m) * unit; slope = np.sqrt(2 * h.max())
    f = np.where(m, 2 * h, -out * slope * 1.2); f = nd.gaussian_filter(f, 1.0) * fat * fat
    k = step / unit; H, W = f.shape; gy, gx = np.arange(0, H - 1, k), np.arange(0, W - 1, k)
    g = nd.map_coordinates(f, np.meshgrid(gy, gx, indexing="ij"), order=1)
    top = np.sqrt(max(g.max(), 1e-6)) + 2 * step; zs = np.arange(-top, top + step, step); zs -= zs[len(zs) // 2]
    # a signed root keeps the surface evenly spaced, so the sides stay smooth
    F = g[:, :, None] - zs[None, None, :] ** 2; F = np.sign(F) * np.sqrt(np.abs(F) + 1e-4)
    v, t, nor, _ = marching_cubes(F, 0, spacing=(step, step, step))
    P = np.stack([v[:, 1] - pad * unit, (H - 1) * unit - v[:, 0] - pad * unit, v[:, 2] + zs[0]], 1)
    n = np.stack([nor[:, 1], -nor[:, 0], nor[:, 2]], 1)
    a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; fn = np.cross(b - a, c - a); fn_v = np.zeros_like(P)
    for i in range(3): np.add.at(fn_v, t[:, i], fn)
    if (fn_v * (P - P.mean(0))).sum() < 0: t = t[:, ::-1]; fn_v = -fn_v
    # smooth the mesh a little, then use its own normals
    from scipy.sparse import coo_matrix
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); N = len(P); A = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (N, N)).tocsr(); A.data[:] = 1; D = sp.diags(1 / np.maximum(1, np.asarray(A.sum(1)).ravel()))
    L = D @ A
    for i in range(24): P = P + (.5 if i % 2 == 0 else -.52) * (L @ P - P)
    return P, normals(P, t), t

def normals(P, t):
    a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; fn = np.cross(b - a, c - a); n = np.zeros_like(P)
    for i in range(3): np.add.at(n, t[:, i], fn)
    return n / np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))

def pack(P, n, t, uv=None, col=None):
    P = np.asarray(P, float); lo, hi = P.min(0), P.max(0); s = float((hi - lo).max()) / 65535; b = lambda a: base64.b64encode(a.tobytes()).decode()
    d = dict(o=[round(float(x), 5) for x in lo], s=s, p=b(((P - lo) / s).round().astype("<u2")), n=b((np.asarray(n) * 127).round().astype("i1")), i=b(np.asarray(t).astype("<u2" if len(P) < 65536 else "<u4")))
    assert len(P) < 65536
    if uv is not None: d["u"] = b((np.clip(uv, 0, 1) * 65535).round().astype("<u2"))
    if col is not None: d["c"] = b((np.clip(col, 0, 1) * 255).round().astype("u1"))
    return d

def poly(pts, S, size):
    im = Image.new("L", (size[0] * 4, size[1] * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in pts], fill=255); return np.array(im.resize(size, Image.LANCZOS)) / 255

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(here, "out"), exist_ok=True); out = {}; px = 300
    font = ImageFont.truetype(os.path.join(here, "bagel.ttf"), px); letters = []; x = 0; unit = None
    capB = font.getbbox("P"); base = font.getmetrics()[0]; cap = base - capB[1]; unit = 1 / cap
    for ch in "RockPal":
        bb = font.getbbox(ch); im = Image.new("L", (bb[2] - bb[0], base + 40)); ImageDraw.Draw(im).text((-bb[0], 0), ch, font=font, fill=255)
        a = np.array(im) / 255.; ys = np.where(a.max(1) > .4)[0]; a = a[ys.min():ys.max() + 1]; low = (base - 1 - ys.max()) * unit
        # half resolution is plenty for the balloon sum
        k = 2; a = np.array(Image.fromarray((a * 255).astype("u1")).resize((a.shape[1] // k, a.shape[0] // k), Image.LANCZOS)) / 255.
        P, n, t = puff(a, unit * k, .034, 1.18); P[:, 1] -= P[:, 1].min()
        w = P[:, 0].max() - P[:, 0].min(); P[:, 0] -= P[:, 0].min()
        letters.append(dict(ch=ch, x=round(x, 4), w=round(float(w), 4), h=round(float(P[:, 1].max()), 4), m=pack(P, n, t))); print(ch, len(P), len(t), round(w, 3), round(P[:, 1].max(), 3), "depth", round(np.ptp(P[:, 2]), 3)); x += w + .035
    out["letters"] = letters; out["wordWidth"] = round(x - .035, 4)
    # heart
    T = np.linspace(0, 2 * np.pi, 200); hx = 16 * np.sin(T) ** 3; hy = 13 * np.cos(T) - 5 * np.cos(2 * T) - 2 * np.cos(3 * T) - np.cos(4 * T)
    P, n, t = puff((nd.gaussian_filter(poly([(80 + a * 4.2, 74 - b * 4.2) for a, b in zip(hx, hy)], 1, (160, 160)), 7) > .47).astype(float), 1 / 134, .05, 1.1); P -= (P.max(0) + P.min(0)) / 2; out["heart"] = pack(P, n, t); print("heart", len(P))
    # star with round points
    st = [(80 + (70 if i % 2 == 0 else 38) * np.sin(i * np.pi / 5), 80 - (70 if i % 2 == 0 else 38) * np.cos(i * np.pi / 5)) for i in range(10)]
    a = nd.gaussian_filter(poly(st, 1, (160, 160)), 5) > .5; P, n, t = puff(a.astype(float), 1 / 140, .05, 1.0); P -= (P.max(0) + P.min(0)) / 2; out["star"] = pack(P, n, t); print("star", len(P))
    # ribbon bow: two loops, two tails, one knot
    def lobe(f, size=(200, 160)):
        yy, xx = np.mgrid[0:size[1], 0:size[0]]; return nd.gaussian_filter(f(xx.astype(float), yy.astype(float)).astype(float), 3)
    loop = lobe(lambda x, y: (x > 12) & (x < 186) & (np.abs(y - 80) < 16 + 52 * np.clip((x - 12) / 120, 0, 1) ** .8 * np.sqrt(np.clip((186 - x) / 60, 0, 1))))
    tail = lobe(lambda x, y: (y > 6) & (np.abs(x - 60 - y * .16) < 12 + y * .17) & (y < 148 - np.clip(26 - np.abs(x - 60 - y * .16) * .9, 0, 40)), (140, 160))
    P1, n1, t1 = puff(loop, 1 / 220, .04, .9); P1[:, 1] -= (P1[:, 1].max() + P1[:, 1].min()) / 2; P1[:, 0] -= P1[:, 0].min() - .02
    P2 = P1 * [-1, 1, 1]; t2 = t1[:, ::-1]; P3, n3, t3 = puff(tail, 1 / 220, .04, .8); P3[:, 0] -= 60 / 220; P3[:, 1] -= P3[:, 1].max() - .04; P3[:, 2] -= .05; P4 = P3 * [-1, 1, 1]; t4 = t3[:, ::-1]
    parts = [(P1, t1), (P2, t2), (P3, t3), (P4, t4)]; P = np.concatenate([p for p, _ in parts]); o = np.cumsum([0] + [len(p) for p, _ in parts[:-1]]); t = np.concatenate([q + k for (_, q), k in zip(parts, o)]); out["bow"] = pack(P, normals(P, t), t); print("bow", len(P))
    json.dump(out, open(os.path.join(here, "out", "toys.json"), "w"), separators=(",", ":")); print(os.path.getsize(os.path.join(here, "out", "toys.json")))
