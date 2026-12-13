"""SarahTopia door sign: the word TOPIA in big block letters, with "Sarah" in script set into the
front of it, in the style of initial-and-name signs, sized for a 30 x 9 in space above a door.

The sign is two layers, glued together with hot glue:
    white - TOPIA joined to a copy of the shape of "Sarah" with an outline round it, so the name has
            white behind it everywhere, even where it runs past the letters or across the gaps
            between them, and a white border round it. A pocket the shape of "Sarah" is sunk into
            its front.
    pink  - "Sarah" itself, which drops into the pocket on a bead of hot glue. The pocket walls line
            it up while the glue sets, and the gap under it leaves room for the bead so it sits level.

Both layers are longer than the bed, so each is cut into pieces. The white layer is cut between
letters, never through one: each piece is whole letters plus the parts of the outlined "Sarah"
that touch them. "Sarah" is cut well away from those seams, so once it's glued in it splints them.

All dimensions are in millimetres. Change the parameters below and re-run from the repo root:

    .venv/Scripts/python sarahtopia-sign/sarahtopia_sign.py

Outputs go to sarahtopia-sign/out:
    back_1.stl, back_2.stl ...   - the white layer, print face up (back on the bed), no supports
    sarah_1.stl, sarah_2.stl ... - "Sarah", already flipped to print face down, no supports
    fit_test_back.stl, fit_test_sarah.stl - a small piece of each, to check the fit first
    sarahtopia_sign.step - the whole sign assembled, for viewing/editing in other CAD tools
    assembly_back.stl, assembly_sarah.stl - the two layers in place, for the preview renders

Axes: X runs left to right across the sign, Y up the wall, Z out of the wall towards the room.
"""

from pathlib import Path

from build123d import (
    Box, Compound, Cylinder, Face, Plane, Polyline, Pos, Rectangle, Rot, Sketch, Text, Vector, Wire,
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
NAME_WIDTH = 0.5         # width of "Sarah" as a fraction of the width of TOPIA, before tilting
NAME_ANGLE = 10.0        # tilt of "Sarah" in degrees, rising to the right
NAME_SHIFT = (0.0, -10.0)  # move "Sarah" right and up from the middle of TOPIA

# ---------------------------------------------------------------- thicknesses and fit
BACK_T = 20.0            # white layer
NAME_T = 8.0             # how far "Sarah" stands proud of the white layer
OUTLINE_W = 2.5          # white border round "Sarah"; it's also the pocket's wall
POCKET_D = 3.0           # depth of the pocket for "Sarah" in the white layer
POCKET_CLEARANCE = 0.3   # gap all round between "Sarah" and the pocket wall
GLUE_GAP = 1.0           # room for the hot glue bead under "Sarah" in the pocket

# ---------------------------------------------------------------- printer (Prusa MK4)
BED_X, BED_Y = 250.0, 210.0
BED_MARGIN = 5.0         # kept clear at the edges of the bed
JOINT_STAGGER = 25.0     # cuts in "Sarah" stay at least this far from seams in the white layer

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
CONFIGURATOR = False    # a one-off sign, not in the configurator app; it also needs fonts that
                        # don't come with Windows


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


def offset_face(face, amount):
    """face grown by amount (shrunk if negative), as valid faces.

    Offsetting the font's curves can produce an invalid face (the S of Script MT Bold does). An
    invalid face corrupts every cut made with it, and the STLs come out non-manifold, so when
    that happens, offset a finely sampled polygon of the outline instead.
    """
    for shape in (face, polygonal(face)):
        try:
            faces = offset(shape, amount).faces()
        except (RuntimeError, ValueError):
            continue
        if faces and all(f.is_valid for f in faces):
            return faces
    raise ValueError(f"can't offset a face of {NAME!r} by {amount} mm; try a different font")


def grow(sketch, amount):
    """Every face of sketch grown by amount, joined into one sketch."""
    return fuse([f for face in sketch.faces() for f in offset_face(face, amount)])


def layout():
    """The letters of WORD left to right, and the fused NAME, as 2D faces."""
    word = sized_text(WORD, WORD_FONT, lambda w, h: min((SPACE_W - 2 * SPACE_MARGIN) / w,
                                                        (SPACE_H - 2 * SPACE_MARGIN) / h))
    letters = sorted(word.faces(), key=lambda f: f.bounding_box().min.X)
    word_w = word.bounding_box().size.X
    name = sized_text(NAME, NAME_FONT, lambda w, h: NAME_WIDTH * word_w / w)
    name = Pos(*NAME_SHIFT) * (Rot(0, 0, NAME_ANGLE) * fuse(name.faces()))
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


def back_pieces(letters, outline):
    """Split the white layer into pieces that fit the bed, without cutting through any letter.

    Each piece is a run of whole letters plus the parts of the outlined name outside the letters
    that touch them. A part that bridges two pieces goes with the left one, so that seam runs
    along the edge of the next letter. Returns the 2D pieces and the X span of each seam.
    """
    frags = (outline - fuse(letters)).faces()
    touches = []
    for f in frags:
        t = [i for i, letter in enumerate(letters) if f.distance_to(letter) < 0.01]
        if not t:
            t = [min(range(len(letters)), key=lambda i: f.distance_to(letters[i]))]
            print(f"  part of {NAME!r} at x = {f.center().X:.0f} touches no letter; "
                  "it prints as a loose bit to glue on")
        touches.append(t)

    def piece(i0, i1):
        """Letters i0 .. i1-1 and the outline parts whose leftmost letter is one of them."""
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
                contact = (fuse(offset_face(f, 0.5)) & letters[k]).bounding_box()
                seams.append((contact.min.X, contact.max.X))
    return [piece(i, j) for i, j in groups], seams


def name_cuts(name, seams):
    """Where to cut "Sarah": through thin strokes, at least JOINT_STAGGER from the white seams."""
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


def build():
    if POCKET_CLEARANCE >= OUTLINE_W - 1.2:
        raise ValueError("the pocket's wall would be under 1.2 mm; widen OUTLINE_W")
    if GLUE_GAP >= POCKET_D:
        raise ValueError("GLUE_GAP must be less than POCKET_D, or Sarah won't sit in the pocket")
    letters, name = layout()
    outline = grow(name, OUTLINE_W)
    pocket = grow(name, POCKET_CLEARANCE)
    key_y, key_xs = keyhole_height(letters) if KEYHOLES else (None, [])

    pocket_cut = extrude(Plane.XY.offset(BACK_T - POCKET_D) * pocket, amount=POCKET_D + 1)
    keyholes = [keyhole(x, key_y) for x in key_xs]
    back_2d, seams = back_pieces(letters, outline)
    back_parts = []
    for piece in back_2d:
        solid = extrude(piece, amount=BACK_T) - pocket_cut
        for k in keyholes:
            solid -= k
        back_parts.append(solid)

    # "Sarah" in place: its bottom GLUE_GAP above the pocket floor, its front NAME_T proud
    name_z = BACK_T - POCKET_D + GLUE_GAP
    name_solid = extrude(Plane.XY.offset(name_z) * name, amount=BACK_T + NAME_T - name_z)
    n_cuts = name_cuts(name, seams)
    nb = name.bounding_box()
    edges = [nb.min.X - 1] + n_cuts + [nb.max.X + 1]
    name_parts = []
    for x0, x1 in zip(edges, edges[1:]):
        box = Pos((x0 + x1) / 2, nb.center().Y, BACK_T) * Box(x1 - x0, nb.size.Y + 10, 40)
        name_parts.append(name_solid & box)
    for part in back_parts + name_parts:
        if not part.is_valid:
            raise RuntimeError("a piece came out as an invalid solid")
    return dict(letters=letters, name=name, pocket=pocket, back_2d=back_2d,
                back_parts=back_parts, name_parts=name_parts, seams=seams, n_cuts=n_cuts,
                key_y=key_y, key_xs=key_xs)


FIT_TEST_SIZE = 40.0


def fit_test(back_2d, back_parts, name_parts, pocket):
    """A square of the white layer, solid all over, where the pocket covers the most of it, and
    the piece of "Sarah" that sits there."""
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
                score = (square & pocket).area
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
    for old in list(OUT.glob("*.stl")) + list(OUT.glob("*.3mf")) + list(OUT.glob("*.png")):
        old.unlink()
    p = build()
    back_parts, name_parts = p["back_parts"], p["name_parts"]

    sign = Compound(back_parts + name_parts)
    sb = sign.bounding_box()
    print(f"sign: {sb.size.X:.0f} x {sb.size.Y:.0f} mm ({sb.size.X / 25.4:.1f} x "
          f"{sb.size.Y / 25.4:.1f} in), {sb.size.Z:.0f} mm deep")
    nb = p["name"].bounding_box()
    print(f"{NAME}: {nb.size.X:.0f} x {nb.size.Y:.0f} mm, with a {OUTLINE_W:g} mm white outline")
    print("white layer seams at x = " + ", ".join(f"{a:.0f}..{b:.0f}" for a, b in p["seams"]))
    print(f"{NAME} cut at x = " + ", ".join(f"{c:.0f}" for c in p["n_cuts"]))
    if KEYHOLES:
        lb = Compound(back_parts).bounding_box()
        print(f"keyholes: round hole {p['key_y'] - lb.min.Y:.0f} mm above the bottom, at x = "
              + ", ".join(f"{x:.0f}" for x in p["key_xs"]))
    # white pieces that "Sarah" doesn't join to the next one hang on their own: say how far apart
    for i, (a, b) in enumerate(zip(p["back_2d"], p["back_2d"][1:])):
        if a.distance_to(b) > 0.01:
            print(f"back_{i + 1} and back_{i + 2} aren't joined: closest gap "
                  f"{a.distance_to(b):.1f} mm")

    total = 0.0
    for prefix, parts, face_down in (("back", back_parts, False), ("sarah", name_parts, True)):
        for i, part in enumerate(parts, 1):
            s = part.bounding_box().size
            total += part.volume
            flag = "" if fits_bed(s) else "  ** too big for the bed **"
            print(f"  {prefix}_{i}.stl  {s.X:.0f} x {s.Y:.0f} x {s.Z:.0f}{flag}")
            save_stl(to_bed(part, face_down), OUT / f"{prefix}_{i}.stl")
    print(f"solid volume {total / 1000:.0f} cm3")

    back_bit, name_bit = fit_test(p["back_2d"], back_parts, name_parts, p["pocket"])
    save_stl(to_bed(back_bit), OUT / "fit_test_back.stl")
    save_stl(to_bed(name_bit, face_down=True), OUT / "fit_test_sarah.stl")

    save_stl(Compound(back_parts), OUT / "assembly_back.stl")
    save_stl(Compound(name_parts), OUT / "assembly_sarah.stl")
    export_step(sign, OUT / "sarahtopia_sign.step")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
