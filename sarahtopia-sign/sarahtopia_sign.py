"""SarahTopia door sign: the word TOPIA in big block letters, with "Sarah" in script stacked on the
front of it, in the style of initial-and-name signs.

The sign is two layers. The back layer is TOPIA joined to a copy of the shape of "Sarah", so the
name has the letters' colour behind it everywhere, even where it runs past their edges or across
the gaps between them. The front layer is "Sarah" itself, in a second colour, sitting flush on
that copy. A hidden tongue under "Sarah" drops into a shallow matching recess in the back layer,
so the two line up by themselves when they're glued.

Behind both, an optional thin rectangle (clear, for a three-colour sign) holds every letter in
place, the T included. Hidden dowel holes, for short pieces of 1.75 mm filament, line each letter
up on it.

All three layers are longer than the bed, so each is cut into pieces. The back layer is cut
between letters, never through one: each piece is whole letters plus the parts of the copy of
"Sarah" that touch them. "Sarah" is cut well away from those seams, so once it's glued on it
splints them. The backing is cut behind the middle of letters, so the letters splint its seams.

All dimensions are in millimetres. Change the parameters below and re-run from the repo root:

    .venv/Scripts/python sarahtopia-sign/sarahtopia_sign.py

Outputs go to sarahtopia-sign/out:
    back_1.stl, back_2.stl ...   - the back layer, print face up (back on the bed), no supports
    sarah_1.stl, sarah_2.stl ... - "Sarah", already flipped to print face down, no supports
    backing_1.stl ...            - the backing, already flipped to print face down, no supports
    fit_test_back.stl, fit_test_sarah.stl - a small piece of each, to check the fit first
    sarahtopia_sign.step - the whole sign assembled, for viewing/editing in other CAD tools
    assembly_back.stl, assembly_sarah.stl, assembly_backing.stl - the layers in place, for the
                                 preview renders

Axes: X runs left to right across the sign, Y up the wall, Z out of the wall towards the room.
"""

from math import ceil
from pathlib import Path

from build123d import (
    Box, Compound, Cylinder, Face, Plane, Polyline, Pos, Rectangle, RectangleRounded, Rot, Sketch,
    Text, Vector, Wire,
    export_step, export_stl, extrude, offset,
)

# ---------------------------------------------------------------- space above the door
SPACE_W = 30 * 25.4      # 762
SPACE_H = 9 * 25.4       # 228.6
SPACE_MARGIN = 6.0       # kept clear inside the space on every side

# ---------------------------------------------------------------- lettering
WORD = "TOPIA"
WORD_FONT = "C:/Windows/Fonts/Montserrat-Black.ttf"
NAME = "Sarah"
NAME_FONT = "C:/Windows/Fonts/SCRIPTBL.TTF"   # Script MT Bold
NAME_WIDTH = 0.6         # width of "Sarah" as a fraction of the width of TOPIA
NAME_SHIFT = (0.0, -10.0)  # move "Sarah" right and up from the middle of TOPIA

# ---------------------------------------------------------------- thicknesses and fit
BACK_T = 20.0            # back layer (letters and the copy of "Sarah")
NAME_T = 8.0             # "Sarah", not counting its tongue
RECESS_D = 2.0           # recess in the back layer for the tongue
TONGUE_INSET = 1.5       # the tongue is this much smaller all round than "Sarah"
CLEARANCE = 0.2          # gap all round between the tongue and its recess

# ---------------------------------------------------------------- clear backing
# A thin rectangle behind the whole sign. 0 leaves it out.
BACKING_T = 2.0          # thin, so clear filament stays see-through rather than milky
BACKING_MARGIN = 5.0     # how far the rectangle reaches past the lettering on every side
BACKING_CORNER_R = 6.0
BACKING_CUT_MARGIN = 20.0  # backing cuts stay this far inside a back piece, so it splints them
DOWEL_D = 2.0            # holes for 1.75 mm filament dowels, through the backing
DOWEL_DEPTH = 5.0        # and this deep into the back of each letter piece
DOWEL_WALL = 3.0         # minimum plastic around a dowel hole, seen from the back

# ---------------------------------------------------------------- printer (Prusa MK4)
BED_X, BED_Y = 250.0, 210.0
BED_MARGIN = 5.0         # kept clear at the edges of the bed
JOINT_STAGGER = 25.0     # cuts in "Sarah" stay at least this far from cuts in the back layer

# ---------------------------------------------------------------- keyhole slots in the back
# Off by default: the backs are left smooth for double-sided tape or Velcro strips.
# Turned on, every letter gets one, all at the same height, so a level row of screws hangs the
# whole sign.
# Sized for a #8 / 4 mm pan- or round-head screw: the head goes in the round hole and the sign
# drops down onto the narrow slot.
KEYHOLES = False
KEY_HEAD_D = 9.5         # round hole and the channel behind the slot
KEY_SHANK_W = 4.6        # slot width
KEY_SLOT_L = 12.0        # how far the sign drops, round-hole centre to slot end
KEY_LIP_T = 3.0          # plastic between the back of the letter and the channel
KEY_CHANNEL_T = 3.5      # channel depth, room for the screw head
KEY_WALL = 4.0           # minimum plastic around the keyhole, seen from the back

# STL tessellation. Much finer than this and the long script curves come out with cracks between
# neighbouring triangles (open edges); 0.05 mm is still far finer than a printer can show.
STL_TOLERANCE = 0.05
STL_ANGULAR_TOLERANCE = 0.3

OUT = Path(__file__).parent / "out"


# ---------------------------------------------------------------- 2D layout
def sized_text(txt, font_path, size_for):
    """Text centred on the origin, rescaled from a 100 mm trial by size_for(width, height)."""
    trial = Text(txt, 100, font_path=font_path).bounding_box().size
    return Text(txt, 100 * size_for(trial.X, trial.Y), font_path=font_path)


def fuse(faces):
    """One sketch from overlapping faces (script letters overlap where they join)."""
    sketch = Sketch() + faces[0]
    for f in faces[1:]:
        sketch += f
    return sketch


def polygonal(face, step=0.25):
    """face with its outline sampled every `step` mm into straight segments."""
    def poly(wire):
        n = max(int(wire.length / step), 20)
        return Wire(Polyline(*[wire.position_at(i / n) for i in range(n)], close=True).edges())
    result = Face(poly(face.outer_wire()), [poly(w) for w in face.inner_wires()])
    # keep it facing the same way as the original, or it extrudes in the opposite direction
    return -result if result.normal_at().Z * face.normal_at().Z < 0 else result


def inset(face, amount):
    """face inset by amount, as valid faces (none if it's too thin to survive).

    Insetting the font's curves can produce an invalid face (the S of Script MT Bold does). An
    invalid face corrupts every cut made with it, and the STLs come out non-manifold, so when
    that happens, inset a finely sampled polygon of the outline instead.
    """
    for shape in (face, polygonal(face)):
        try:
            faces = offset(shape, -amount).faces()
        except (RuntimeError, ValueError):
            return []
        if all(f.is_valid for f in faces):
            return faces
    raise ValueError(f"can't inset a face of {NAME!r} by {amount} mm; try a different font")


def shrink(sketch, amount):
    """Inset each face by amount, dropping any stroke too thin to survive it."""
    faces = [f for face in sketch.faces() for f in inset(face, amount)]
    return fuse(faces)


def layout():
    """The letters of WORD left to right, and the fused NAME, as 2D faces."""
    word = sized_text(WORD, WORD_FONT, lambda w, h: min((SPACE_W - 2 * SPACE_MARGIN) / w,
                                                        (SPACE_H - 2 * SPACE_MARGIN) / h))
    letters = sorted(word.faces(), key=lambda f: f.bounding_box().min.X)
    word_w = word.bounding_box().size.X
    name = sized_text(NAME, NAME_FONT, lambda w, h: NAME_WIDTH * word_w / w)
    name = Pos(*NAME_SHIFT) * fuse(name.faces())
    return letters, name


def strip(x, bb):
    return Pos(x, bb.center().Y) * Rectangle(0.5, bb.size.Y + 20)


def window(x0, x1, bb):
    return Pos((x0 + x1) / 2, bb.center().Y) * Rectangle(x1 - x0, bb.size.Y + 20)


def fits_bed(size):
    lim_x, lim_y = BED_X - 2 * BED_MARGIN, BED_Y - 2 * BED_MARGIN
    return (size.X <= lim_x and size.Y <= lim_y) or (size.Y <= lim_x and size.X <= lim_y)


def choose_cuts(shape, candidates, what):
    """Fewest cuts from candidates (sorted X positions) that leave every piece fitting the bed."""
    bb = shape.bounding_box()
    edges = [bb.min.X - 1]
    ends = candidates + [bb.max.X + 1]
    while edges[-1] < bb.max.X:
        ok = [c for c in ends if c > edges[-1]
              and fits_bed((shape & window(edges[-1], c, bb)).bounding_box().size)]
        if not ok:
            raise ValueError(f"can't cut {what} into pieces that fit the bed")
        edges.append(max(ok))
    return edges[1:-1]


def back_pieces(letters, name):
    """Split the back layer into pieces that fit the bed, without cutting through any letter.

    Each piece is a run of whole letters plus the parts of NAME outside the letters that touch
    them. A part of NAME that bridges two pieces goes with the left one, so that seam runs along
    the edge of the next letter. Returns the 2D pieces and the X span of each seam.
    """
    frags = (name - fuse(letters)).faces()
    touches = []
    for f in frags:
        t = [i for i, letter in enumerate(letters) if f.distance_to(letter) < 0.01]
        if not t:
            t = [min(range(len(letters)), key=lambda i: f.distance_to(letters[i]))]
            print(f"  part of {NAME!r} at x = {f.center().X:.0f} touches no letter; "
                  "it prints as a loose bit to glue on")
        touches.append(t)

    def piece(i0, i1):
        """Letters i0 .. i1-1 and the parts of NAME whose leftmost letter is one of them."""
        faces = list(letters[i0:i1])
        faces += [f for f, t in zip(frags, touches) if i0 <= min(t) < i1]
        return fuse(faces)

    groups, i = [], 0
    while i < len(letters):
        j = i + 1
        while j < len(letters) and fits_bed(piece(i, j + 1).bounding_box().size):
            j += 1
        if not fits_bed(piece(i, j).bounding_box().size):
            raise ValueError(f"letter {WORD[i]!r} with its part of {NAME!r} is too big for the bed")
        groups.append((i, j))
        i = j

    seams = []
    for f, t in zip(frags, touches):
        owner = next(g for g in groups if g[0] <= min(t) < g[1])
        for k in t:
            if not owner[0] <= k < owner[1]:
                contact = (offset(f, 0.5) & letters[k]).bounding_box()
                seams.append((contact.min.X, contact.max.X))
    return [piece(i, j) for i, j in groups], seams


def name_cuts(name, seams):
    """Where to cut "Sarah": through thin strokes, at least JOINT_STAGGER from the back seams."""
    bb = name.bounding_box()
    candidates = []
    x = bb.min.X + 10
    while x < bb.max.X - 10:
        if all(x < a - JOINT_STAGGER or x > b + JOINT_STAGGER for a, b in seams):
            across = strip(x, bb) & name
            # crossing one stroke only, so the cut can't free a loose sliver
            if across.area > 0 and len(across.faces()) == 1:
                candidates.append((x, across.area / 0.5))
        x += 1.0
    # keep only the local minima of cut length, so cuts land on thin strokes
    thin = [x for i, (x, length) in enumerate(candidates)
            if all(length <= l2 for x2, l2 in candidates[max(0, i - 8):i + 9])]
    return choose_cuts(name, thin, NAME)


def keyhole_height(letters):
    """Height of the round hole's centre, the highest one where every letter has room.

    Returns it and the X position of the keyhole in each letter.
    """
    r = KEY_HEAD_D / 2 + KEY_WALL
    regions = [(letter, Compound(letter.edges())) for letter in letters]

    def fits(region, x, y):
        face, edges = region
        for t in range(0, int(KEY_SLOT_L) + 1, 2):
            p = Vector(x, y + t)
            if not face.is_inside(p) or edges.distance_to(p) < r:
                return False
        return True

    top = max(l.bounding_box().max.Y for l in letters)
    bottom = min(l.bounding_box().min.Y for l in letters)
    y = top - r - KEY_SLOT_L
    while y > bottom + r:
        xs = []
        for letter, region in zip(letters, regions):
            lb, cx = letter.bounding_box(), letter.center().X
            cands = sorted((lb.min.X + i for i in range(0, int(lb.size.X) + 1, 2)),
                           key=lambda x: abs(x - cx))
            hit = next((x for x in cands if fits(region, x, y)), None)
            if hit is None:
                break
            xs.append(hit)
        else:
            return y, xs
        y -= 2.0
    raise ValueError("no height where every letter has room for a keyhole")


# ---------------------------------------------------------------- 3D parts
def keyhole(x, y):
    """Keyhole cutter at (x, y), opening in the back of a letter (z = 0)."""
    depth = KEY_LIP_T + KEY_CHANNEL_T
    hole = Pos(x, y, depth / 2) * Cylinder(KEY_HEAD_D / 2, depth)
    slot = Pos(x, y + KEY_SLOT_L / 2, KEY_LIP_T / 2) * Box(KEY_SHANK_W, KEY_SLOT_L, KEY_LIP_T + 0.02)
    channel = (Pos(x, y + KEY_SLOT_L / 2, KEY_LIP_T + KEY_CHANNEL_T / 2)
               * Box(KEY_HEAD_D, KEY_SLOT_L, KEY_CHANNEL_T))
    top = Pos(x, y + KEY_SLOT_L, KEY_LIP_T + KEY_CHANNEL_T / 2) * Cylinder(
        KEY_HEAD_D / 2, KEY_CHANNEL_T)
    end = Pos(x, y + KEY_SLOT_L, KEY_LIP_T / 2) * Cylinder(KEY_SHANK_W / 2, KEY_LIP_T + 0.02)
    return Pos(0, 0, -0.01) * (hole + slot + channel + top + end)


def backing_rect(letters):
    """The backing rectangle: the lettering's bounding box plus BACKING_MARGIN all round."""
    bb = fuse(letters).bounding_box()
    w, h = bb.size.X + 2 * BACKING_MARGIN, bb.size.Y + 2 * BACKING_MARGIN
    if w > SPACE_W or h > SPACE_H:
        raise ValueError("the backing is bigger than the space; lower BACKING_MARGIN")
    return Pos(bb.center().X, bb.center().Y) * RectangleRounded(w, h, BACKING_CORNER_R)


def backing_cuts(rect, back_2d):
    """Fewest straight cuts that make backing pieces fit the bed. Each cut is at least
    BACKING_CUT_MARGIN inside one back piece, where the letters cover the most of the cut line."""
    bb = rect.bounding_box()
    max_len = BED_X - 2 * BED_MARGIN
    if bb.size.Y > BED_Y - 2 * BED_MARGIN:
        raise ValueError("the backing is too tall for the bed")
    back = fuse([f for piece in back_2d for f in piece.faces()])
    candidates = {}
    for piece in back_2d:
        pb = piece.bounding_box()
        x = pb.min.X + BACKING_CUT_MARGIN
        while x <= pb.max.X - BACKING_CUT_MARGIN:
            candidates[x] = (strip(x, bb) & back).area / 0.5
            x += 1.0
    # choose all the cuts together: every piece fits, and the letters cover the most cut line
    xs = sorted(candidates)
    best = {x: (candidates[x], [x]) for x in xs if x - bb.min.X <= max_len}
    for _ in range(ceil(bb.size.X / max_len) - 2):
        best = {x: max(((s + candidates[x], cuts + [x]) for p, (s, cuts) in best.items()
                        if 0 < x - p <= max_len), default=None) for x in xs}
        best = {x: v for x, v in best.items() if v}
    finals = [v for x, v in best.items() if bb.max.X - x <= max_len]
    if not finals:
        raise ValueError("no place to cut the backing behind letters; "
                         "lower BACKING_CUT_MARGIN")
    return max(finals)[1]


def dowel_points(piece, cuts):
    """Two dowel positions in a back piece, as far apart as they'll go, with DOWEL_WALL of plastic
    round them and clear of the backing cuts."""
    r = DOWEL_D / 2 + DOWEL_WALL
    edges = Compound(piece.edges())
    faces = piece.faces()
    bb = piece.bounding_box()
    ok = []
    y = bb.min.Y + r
    while y <= bb.max.Y - r:
        x = bb.min.X + r
        while x <= bb.max.X - r:
            p = Vector(x, y)
            if (all(abs(x - c) > r for c in cuts) and any(f.is_inside(p) for f in faces)
                    and edges.distance_to(p) >= r):
                ok.append(p)
            x += 4.0
        y += 4.0
    if len(ok) < 2:
        raise ValueError("a back piece has no room for two dowel holes; lower DOWEL_WALL")
    c = piece.center()
    p1 = max(ok, key=lambda p: (p - c).length)
    p2 = max(ok, key=lambda p: (p - p1).length)
    return [p1, p2]


def build():
    letters, name = layout()
    back = fuse(letters + name.faces())
    tongue = shrink(name, TONGUE_INSET)
    recess = shrink(name, TONGUE_INSET - CLEARANCE)
    key_y, key_xs = keyhole_height(letters) if KEYHOLES else (None, [])

    if KEYHOLES and BACKING_T > 0:
        raise ValueError("keyholes are for hanging without the backing; set BACKING_T = 0")

    recess_cut = extrude(Plane.XY.offset(BACK_T - RECESS_D) * recess, amount=RECESS_D + 1)
    keyholes = [keyhole(x, key_y) for x in key_xs]
    back_2d, seams = back_pieces(letters, name)

    backing_parts, b_cuts, dowels = [], [], []
    if BACKING_T > 0:
        rect = backing_rect(letters)
        b_cuts = backing_cuts(rect, back_2d)
        dowels = [dowel_points(piece, b_cuts) for piece in back_2d]

    back_parts = []
    for piece, pts in zip(back_2d, dowels or [[]] * len(back_2d)):
        solid = extrude(piece, amount=BACK_T) - recess_cut
        for k in keyholes:
            solid -= k
        for pt in pts:
            solid -= Pos(pt.X, pt.Y, DOWEL_DEPTH / 2 - 0.01) * Cylinder(DOWEL_D / 2, DOWEL_DEPTH)
        back_parts.append(solid)

    if BACKING_T > 0:
        holes = [Pos(pt.X, pt.Y, -BACKING_T / 2) * Cylinder(DOWEL_D / 2, BACKING_T + 1)
                 for pts in dowels for pt in pts]
        for piece in split(rect, b_cuts):
            solid = Pos(0, 0, -BACKING_T) * extrude(piece, amount=BACKING_T)
            for h in holes:
                solid -= h
            backing_parts.append(solid)

    # "Sarah" in place: front face at BACK_T + NAME_T, tongue reaching down into the recess
    tongue_d = RECESS_D - 0.2
    name_solid = (extrude(Plane.XY.offset(BACK_T) * name, amount=NAME_T)
                  + extrude(Plane.XY.offset(BACK_T - tongue_d) * tongue, amount=tongue_d + 0.5))
    n_cuts = name_cuts(name, seams)
    nb = name.bounding_box()
    edges = [nb.min.X - 1] + n_cuts + [nb.max.X + 1]
    name_parts = []
    for x0, x1 in zip(edges, edges[1:]):
        box = Pos((x0 + x1) / 2, nb.center().Y, BACK_T) * Box(x1 - x0, nb.size.Y + 10, 40)
        name_parts.append(name_solid & box)
    return dict(letters=letters, name=name, back=back, recess=recess, back_2d=back_2d,
                back_parts=back_parts, name_parts=name_parts, seams=seams, n_cuts=n_cuts,
                key_y=key_y, key_xs=key_xs, backing_parts=backing_parts, b_cuts=b_cuts,
                dowels=dowels)


def split(shape_2d, cuts):
    """2D pieces of shape_2d between consecutive straight cuts at the given X positions."""
    bb = shape_2d.bounding_box()
    edges = [bb.min.X - 1] + cuts + [bb.max.X + 1]
    return [shape_2d & window(x0, x1, bb) for x0, x1 in zip(edges, edges[1:])]


FIT_TEST_SIZE = 40.0


def fit_test(back_2d, back_parts, name_parts, recess):
    """A square of the back layer, solid all over, where the recess covers the most of it, and the
    piece of "Sarah" that sits there."""
    s = FIT_TEST_SIZE
    best = None
    for piece, part in zip(back_2d, back_parts):
        bb = piece.bounding_box()
        for i in range(int((bb.size.X - s) / 5) + 1):
            for j in range(int((bb.size.Y - s) / 5) + 1):
                c = Vector(bb.min.X + s / 2 + 5 * i, bb.min.Y + s / 2 + 5 * j)
                square = Pos(c.X, c.Y) * Rectangle(s, s)
                if (square - piece).area > 1:
                    continue
                score = (square & recess).area
                if best is None or score > best[0]:
                    best = (score, c, part)
    if best is None:
        raise ValueError("no spot for the fit test")
    _, c, part = best
    crop = Pos(c.X, c.Y, BACK_T) * Box(s, s, 40)
    return part & crop, Compound(name_parts) & crop


def save_stl(shape, path):
    export_stl(shape, path, tolerance=STL_TOLERANCE, angular_tolerance=STL_ANGULAR_TOLERANCE)


def to_bed(part, face_down=False):
    """Move a part so it sits on the bed at the origin, flipped over if face_down."""
    if face_down:
        part = Rot(180, 0, 0) * part
    bb = part.bounding_box()
    return Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * part


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.stl"):
        old.unlink()
    p = build()
    back_parts, name_parts, backing_parts = p["back_parts"], p["name_parts"], p["backing_parts"]

    sign = Compound(back_parts + name_parts + backing_parts)
    sb = sign.bounding_box()
    print(f"sign: {sb.size.X:.0f} x {sb.size.Y:.0f} mm ({sb.size.X / 25.4:.1f} x "
          f"{sb.size.Y / 25.4:.1f} in), {sb.size.Z:.0f} mm deep")
    nb = p["name"].bounding_box()
    print(f"{NAME}: {nb.size.X:.0f} x {nb.size.Y:.0f} mm")
    print("back layer seams at x = " + ", ".join(f"{a:.0f}..{b:.0f}" for a, b in p["seams"]))
    print(f"{NAME} cut at x = " + ", ".join(f"{c:.0f}" for c in p["n_cuts"]))
    lb = Compound(back_parts).bounding_box()
    if backing_parts:
        print(f"backing cut at x = " + ", ".join(f"{c:.0f}" for c in p["b_cuts"])
              + f"; {sum(len(d) for d in p['dowels'])} dowel holes, {DOWEL_D:g} mm")
    if KEYHOLES:
        print(f"keyholes: round hole {p['key_y'] - lb.min.Y:.0f} mm above the bottom, at x = "
              + ", ".join(f"{x:.0f}" for x in p["key_xs"]))
    # back pieces that "Sarah" doesn't join to the next one hang on their own: say how far apart
    joined = {i for i, piece in enumerate(p["back_2d"][:-1])
              if piece.distance_to(p["back_2d"][i + 1]) < 0.01}
    for i, (a, b) in enumerate(zip(p["back_2d"], p["back_2d"][1:])):
        if i not in joined and not backing_parts:
            print(f"back_{i + 1} and back_{i + 2} aren't joined: closest gap "
                  f"{a.distance_to(b):.1f} mm, bottoms level")

    total = 0.0
    for prefix, parts, face_down in (("back", back_parts, False), ("sarah", name_parts, True),
                                     ("backing", backing_parts, True)):
        for i, part in enumerate(parts, 1):
            s = part.bounding_box().size
            total += part.volume
            flag = "" if fits_bed(s) else "  ** too big for the bed **"
            print(f"  {prefix}_{i}.stl  {s.X:.0f} x {s.Y:.0f} x {s.Z:.0f}{flag}")
            save_stl(to_bed(part, face_down), OUT / f"{prefix}_{i}.stl")
    print(f"solid volume {total / 1000:.0f} cm3")

    back_bit, name_bit = fit_test(p["back_2d"], back_parts, name_parts, p["recess"])
    save_stl(to_bed(back_bit), OUT / "fit_test_back.stl")
    save_stl(to_bed(name_bit, face_down=True), OUT / "fit_test_sarah.stl")

    save_stl(Compound(back_parts), OUT / "assembly_back.stl")
    save_stl(Compound(name_parts), OUT / "assembly_sarah.stl")
    if backing_parts:
        save_stl(Compound(backing_parts), OUT / "assembly_backing.stl")
    else:
        (OUT / "assembly_backing.stl").unlink(missing_ok=True)
    export_step(sign, OUT / "sarahtopia_sign.step")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
