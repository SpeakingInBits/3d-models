"""Baroque acanthus-scroll applique: a symmetric relief with a flat back, for printing or for
making a silicone mold.

The design is built the way a carver blocks out a relief: every stem, leaf lobe and petal is a
stroke of a round-ended "brush" dragged along a curve, and the strokes are stacked into a height
map. Leaf veins are carved back into it afterwards. The right half is designed and mirrored. The
height map is then turned into a closed, flat-backed mesh with marching cubes.

    out/applique_full.ply - the full-resolution mesh (about 4 million triangles, not in git)
    out/heightmap.png     - the height map, white = tallest

finish_in_blender.py then reduces the mesh in Blender, exports the STL to print, renders the
previews and saves a .blend file to sculpt on.

Run from the repo root:  .venv/Scripts/python baroque-applique/applique.py
"""

from pathlib import Path

import numpy as np
import pyvista as pv
from scipy.ndimage import gaussian_filter, label

# ---------------------------------------------------------------- parameters (mm)

WIDTH = 240.0            # overall width; the whole design is scaled to fit it
RELIEF = 1.0             # scales the height of the relief (1.0 = about 10 mm at the tallest point)
RES = 0.15               # height-map and mesh resolution
SMOOTH = 0.25            # blur that softens stroke edges and the creases between strokes
MIN_WIDTH = 2.4          # thinnest stroke, so fine tips still print with a 0.4 mm nozzle

OUT = Path(__file__).parent / "out"
CONFIGURATOR = False    # not in the configurator app: the STL to print comes from Blender
FULL_MESH = OUT / "applique_full.ply"   # full resolution, about 100 MB; not kept in git

# the drawing area, in design units (mm at WIDTH = 240)
X0, X1, Y0, Y1 = -124.0, 124.0, -50.0, 50.0


# ---------------------------------------------------------------- curves

def spline(points, step=0.2):
    """Catmull-Rom curve through points, resampled every `step` mm."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1:i + 3]
        n = max(int(np.linalg.norm(p2 - p1) / step), 2)
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-2][None])
    return resample(np.vstack(out), step)


def resample(path, step):
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(int(s[-1] / step), 2)
    si = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(si, s, path[:, 0]), np.interp(si, s, path[:, 1])])


def spiral(center, r_start, r_end, a_start, turns, ccw=True):
    """Points of a spiral around center, radius going from r_start to r_end."""
    n = max(int(abs(turns) * 48), 8)
    a = a_start + np.linspace(0, 2 * np.pi * turns, n) * (1 if ccw else -1)
    r = np.linspace(r_start, r_end, n)
    return np.column_stack([center[0] + r * np.cos(a), center[1] + r * np.sin(a)])


def frames(path):
    """Unit tangents and left-hand normals along a path."""
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    return t, np.column_stack([-t[:, 1], t[:, 0]])


def rot(v, deg):
    a = np.radians(deg)
    return np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a)])


# ---------------------------------------------------------------- the height map

class Relief:
    def __init__(self):
        self.xs = np.arange(X0, X1 + RES / 2, RES)
        self.ys = np.arange(Y0, Y1 + RES / 2, RES)
        self.h = np.full((len(self.ys), len(self.xs)), -1.0)
        self.carves = []

    def _window(self, cx, cy, r):
        i0 = max(int((cx - r - X0) / RES), 0)
        i1 = min(int((cx + r - X0) / RES) + 2, len(self.xs))
        j0 = max(int((cy - r - Y0) / RES), 0)
        j1 = min(int((cy + r - Y0) / RES) + 2, len(self.ys))
        xx, yy = np.meshgrid(self.xs[i0:i1], self.ys[j0:j1])
        return (slice(j0, j1), slice(i0, i1)), ((xx - cx) ** 2 + (yy - cy) ** 2) / r ** 2

    def dab(self, cx, cy, r, h, base=0.0):
        """One brush dab: a dome of radius r rising from `base` to `base + h`."""
        win, d2 = self._window(cx, cy, r)
        dome = np.where(d2 < 1, base + h * np.sqrt(np.clip(1 - d2, 0, 1)), -1.0)
        np.maximum(self.h[win], dome, out=self.h[win])

    def stroke(self, path, r, h, base=0.0):
        """Drag the brush along path. r and h are numbers or functions of t in 0..1."""
        rf = r if callable(r) else (lambda t, r=r: r)
        hf = h if callable(h) else (lambda t, h=h: h)
        bf = base if callable(base) else (lambda t, b=base: b)
        path = resample(np.asarray(path, float), 0.15)
        n = len(path)
        for i, (x, y) in enumerate(path):
            t = i / max(n - 1, 1)
            rr = max(rf(t), MIN_WIDTH / 2)
            self.dab(x, y, rr, hf(t) * RELIEF, bf(t) * RELIEF)

    def carve(self, path, r, depth):
        """A groove along path, cut after everything is built (leaf veins)."""
        self.carves.append((np.asarray(path, float), r, depth))

    def finish(self):
        for path, r, depth in self.carves:
            rf = r if callable(r) else (lambda t, r=r: r)
            path = resample(path, 0.15)
            cut = np.zeros_like(self.h)
            for i, (x, y) in enumerate(path):
                t = i / max(len(path) - 1, 1)
                win, d2 = self._window(x, y, rf(t))
                np.maximum(cut[win], np.where(d2 < 1, depth * RELIEF * (1 - d2), 0), out=cut[win])
            # never cut more than half way down, so a groove can't break a stroke apart
            self.h = np.where(self.h > 0, np.maximum(self.h - cut, self.h * 0.5), self.h)
        # mirror the right half onto the left
        self.h = np.maximum(self.h, self.h[:, ::-1])
        inside = self.h > 0
        soft = gaussian_filter(np.where(inside, self.h, 0), SMOOTH / RES)
        self.h = np.where(inside, np.maximum(soft, 0.35), -1.0)
        parts = label(inside)[1]
        if parts > 1:
            print(f"  ** the design is in {parts} separate pieces; join them before printing **")
        return self.h


# ---------------------------------------------------------------- ornament

def taper(a, b, power=1.0):
    return lambda t: a + (b - a) * t ** power


def swell(a, mid, b):
    """a at the start, mid in the middle, b at the end."""
    return lambda t: (a + (mid - a) * np.sin(np.pi * min(t, 0.5))) if t < 0.5 else \
        (b + (mid - b) * np.sin(np.pi * t))


def leaf(rl, points, width, height, sides=(1, -1), lobes=4, lobe_angle=58, base=0.0,
         curl=1.0, fingers=3):
    """An acanthus leaf along a spine through points: a swelling midrib with curling, toothed
    lobes on one or both sides, and carved veins. sides: +1 = left of travel, -1 = right."""
    spine = spline(points)
    tang, norm = frames(spine)
    n = len(spine)
    # the blade: a broad low dome under everything, then the raised midrib
    rl.stroke(spine, swell(width * 0.4, width * 0.7, width * 0.25), swell(height * 0.5, height * 0.6,
                                                                           height * 0.4), base)
    rl.stroke(spine, swell(width * 0.3, width * 0.45, width * 0.15),
              swell(height * 0.85, height, height * 0.6), base)
    rl.carve(spine[int(n * 0.05):int(n * 0.85)], swell(0.5, width * 0.12, 0.4), height * 0.22)
    for k in range(lobes):
        t = 0.12 + 0.72 * k / max(lobes - 1, 1)
        i = int(t * (n - 1))
        p, T, N = spine[i], tang[i], norm[i]
        scale = 1.0 - 0.45 * t
        length = width * 1.8 * scale
        for s in sides:
            out = rot(T, s * (lobe_angle - 20 * t))
            tip = p + out * length + T * length * 0.35
            ctrl = [p, p + out * length * 0.55 + T * length * 0.05,
                    tip, tip + T * length * 0.25 * curl - N * s * length * 0.15 * curl]
            lobe = spline(ctrl)
            lh = height * (0.85 - 0.25 * t)
            rl.stroke(lobe, swell(width * 0.45 * scale, width * 0.7 * scale, width * 0.3 * scale),
                      swell(lh * 0.8, lh, lh * 0.6), base)
            rl.carve(lobe[int(len(lobe) * 0.2):int(len(lobe) * 0.6)], 0.4, lh * 0.1)
            # the lobe ends in pointed, curling fingers
            lt, _ = frames(lobe)
            end, d = lobe[-1], lt[-1]
            for f in range(fingers):
                ang = s * (-45 + 90 * f / max(fingers - 1, 1))
                fd = rot(d, ang)
                fl = width * 1.0 * scale
                fp = [end - d * width * 0.3 * scale, end + fd * fl * 0.6,
                      end + fd * fl + rot(fd, s * 75) * fl * 0.3]
                rl.stroke(spline(fp), taper(width * 0.3 * scale, width * 0.12, 1.0),
                          taper(lh * 0.7, lh * 0.45), base)


def scroll(rl, points, r, h, curl_center=None, curl_turns=1.2, curl_r=6.0, ccw=True, base=0.0):
    """A stem along points, optionally ending in a spiral curl, with a ridge carved along it."""
    path = spline(points)
    if curl_center is not None:
        last = path[-1]
        a0 = np.arctan2(last[1] - curl_center[1], last[0] - curl_center[0])
        r0 = np.hypot(*(last - curl_center))
        path = np.vstack([path, spiral(curl_center, r0, curl_r * 0.35, a0, curl_turns, ccw)])
    rl.stroke(path, taper(r, r * 0.55), taper(h, h * 0.7), base)
    rl.carve(path[int(len(path) * 0.05):int(len(path) * 0.8)], r * 0.3, h * 0.12)
    return path


def rosette(rl, center, radius, height, petals=8, base=0.0):
    """A round flower: a ring of cupped petals around a domed, bead-studded centre."""
    cx, cy = center
    for k in range(petals):
        a = 2 * np.pi * (k + 0.5) / petals
        d = np.array([np.cos(a), np.sin(a)])
        p0 = np.array(center) + d * radius * 0.25
        p1 = np.array(center) + d * radius * 0.85 + rot(d, 90) * radius * 0.12
        rl.stroke(spline([p0, (p0 + p1) / 2 + rot(d, 90) * radius * 0.08, p1]),
                  taper(radius * 0.32, radius * 0.18), taper(height * 0.75, height * 0.45), base)
    rl.dab(cx, cy, radius * 0.42, height, base)
    for k in range(6):
        a = 2 * np.pi * k / 6
        rl.dab(cx + np.cos(a) * radius * 0.2, cy + np.sin(a) * radius * 0.2, radius * 0.13,
               height * 0.25, base + height * 0.75)


def bud(rl, points, width, height, base=0.0):
    """A closed bud: overlapping scales up a teardrop."""
    spine = spline(points)
    n = len(spine)
    rl.stroke(spine, swell(width * 0.8, width, width * 0.3), swell(height * 0.7, height,
                                                                    height * 0.6), base)
    for k in range(4):
        i = int((0.15 + 0.2 * k) * (n - 1))
        rl.dab(spine[i][0], spine[i][1], width * (0.75 - 0.12 * k), height * (1.08 - 0.05 * k),
               base)
    rl.carve(spine[int(n * 0.1):int(n * 0.8)], 0.5, height * 0.15)


def design():
    rl = Relief()

    # --- the big scroll on the right: a stem from the bouquet's foot, round to a volute
    stem = [(6, -33), (28, -39), (55, -38), (80, -31), (97, -16), (102, 3), (95, 21),
            (80, 31), (63, 28), (55, 16)]
    scroll(rl, stem, 3.0, 4.5, curl_center=(68, 9), curl_turns=1.15, curl_r=12, ccw=True)
    rosette(rl, (70, 8), 9.5, 6.5, petals=9)

    # --- the top frond: from the bouquet, sweeping right over the scroll, curling down
    frond = [(8, 14), (24, 30), (48, 39), (75, 41), (98, 37), (113, 27), (116, 16), (110, 12)]
    leaf(rl, frond, 7.0, 5.0, sides=(-1,), lobes=7, lobe_angle=55)
    scroll(rl, [(110, 12), (106, 16)], 1.6, 3.5, curl_center=(108, 18), curl_turns=1.0,
           curl_r=5, ccw=False)

    # --- leaves along the scroll
    leaf(rl, [(84, -28), (102, -36), (116, -34), (120, -24), (115, -20)], 4.5, 4.2,
         sides=(1,), lobes=4, lobe_angle=60)
    leaf(rl, [(36, -36), (44, -26), (46, -16), (41, -12)], 4.2, 4.0, sides=(-1, 1), lobes=3)
    leaf(rl, [(99, 8), (112, 4), (119, -6), (114, -10)], 3.8, 3.8, sides=(1,), lobes=3)

    # --- tendrils
    scroll(rl, [(22, 14), (30, 6), (40, 8)], 1.4, 3.2, curl_center=(41, 13), curl_turns=1.4,
           curl_r=5, ccw=True)
    leaf(rl, [(60, -36), (66, -24), (63, -12), (67, -3)], 4.0, 4.4, sides=(1, -1), lobes=3,
         lobe_angle=50)

    # --- the central bouquet (drawn on the right; the mirror completes it)
    leaf(rl, [(3, -33), (16, -40), (29, -42), (36, -35), (32, -30)], 5.0, 6.0, sides=(1,),
         lobes=4, base=0.5)
    leaf(rl, [(2, -28), (14, -16), (24, -2), (30, 8), (26, 13)], 6.0, 7.0, sides=(-1, 1),
         lobes=4, base=1.0)
    leaf(rl, [(1, -22), (7, -4), (11, 14), (9, 24), (5, 22)], 5.0, 7.5, sides=(-1,), lobes=4,
         base=1.5)
    leaf(rl, [(0, -36), (0, -14), (0, 10), (0, 30)], 8.0, 9.0, sides=(1, -1), lobes=4,
         lobe_angle=50, base=1.0)
    bud(rl, [(0, 26), (0, 34), (0, 43)], 5.0, 3.0, base=7.0)

    return rl.finish()


# ---------------------------------------------------------------- mesh

def mesh(h):
    """Closed, flat-backed surface of the relief: inside where 0 < z < height."""
    top = float(h.max()) + RES * 2
    zs = np.arange(-RES, top + RES, RES)
    hp = np.pad(h, 1, constant_values=-1.0)
    vol = np.minimum(hp[None, :, :] - zs[:, None, None], zs[:, None, None])
    vol = np.where(zs[:, None, None] < 0, -RES, vol)
    grid = pv.ImageData(dimensions=(hp.shape[1], hp.shape[0], len(zs)), spacing=(RES, RES, RES),
                        origin=(X0 - RES, Y0 - RES, zs[0]))
    grid.point_data["v"] = vol.astype(np.float32).ravel()
    surf = grid.contour([0.0], scalars="v", method="flying_edges")
    surf = surf.triangulate()
    bottom = surf.points[:, 2] < RES * 0.5
    surf = surf.smooth_taubin(n_iter=20, pass_band=0.1)
    pts = surf.points.copy()
    pts[bottom, 2] = 0.0            # keep the back dead flat for the bed and the mold
    pts[:, 2] = np.maximum(pts[:, 2], 0.0)
    b = surf.bounds
    scale = WIDTH / (b[1] - b[0])
    pts[:, 0] = (pts[:, 0] - b[0]) * scale
    pts[:, 1] = (pts[:, 1] - b[2]) * scale
    pts[:, 2] *= scale
    surf.points = pts
    return surf


def main():
    OUT.mkdir(exist_ok=True)
    h = design()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.imsave(OUT / "heightmap.png", np.clip(h, 0, None)[::-1], cmap="gray")
    print(f"height map {h.shape[1]} x {h.shape[0]}, tallest {h.max():.1f} mm")
    surf = mesh(h)
    b = surf.bounds
    ok = surf.n_open_edges == 0 and surf.is_manifold
    print(f"applique {b[1] - b[0]:.0f} x {b[3] - b[2]:.0f} x {b[5] - b[4]:.1f} mm, "
          f"{surf.n_cells} triangles, closed: {ok}")
    if not ok:
        raise RuntimeError("the full-resolution mesh isn't closed")
    surf.save(FULL_MESH)
    print("wrote", FULL_MESH, "- now run finish_in_blender.py")


if __name__ == "__main__":
    main()
