# SarahTopia Sign

An above-door sign for a 30 × 9 in space: **TOPIA** in big block letters with **Sarah** in script
stacked on the front, in the style of initial-and-name signs.

The sign is two layers in two colours:

- **The back layer** is TOPIA joined to a copy of the shape of "Sarah". The name has the letters'
  colour behind it everywhere, including where it crosses the O's hole and the gaps between
  letters.
- **The front layer** is "Sarah" itself, sitting flush on that copy and standing 8 mm proud. A
  hidden tongue under it drops into a shallow recess in the back layer, so the two line up by
  themselves when you glue them.

| Front | Exploded | Back |
|---|---|---|
| ![Front](out/preview_angle.png) | ![Exploded](out/preview_exploded.png) | ![Back](out/preview_back.png) |

![Above a door](out/preview_on_wall.png)

The finished sign is 750 × 161 mm (29.5 × 6.3 in) and 28 mm (1.1 in) deep. TOPIA is as big as
the 30 in width allows; at that width it's 6.3 in tall, so it doesn't use the full 9 in.

## Files to print

Designed for a Prusa MK4 printing PETG (not yet test-printed). Print the back layer in one colour
and "Sarah" in another, for example white and pink.

| File | Size (mm) | Notes |
|---|---|---|
| [out/back_1.stl](out/back_1.stl) | 142 × 154 × 20 | T |
| [out/back_2.stl](out/back_2.stl) | 192 × 161 × 20 | O, with the backing for the S |
| [out/back_3.stl](out/back_3.stl) | 163 × 154 × 20 | P, with the backing for "ar" |
| [out/back_4.stl](out/back_4.stl) | 83 × 154 × 20 | I, with the backing for "a" |
| [out/back_5.stl](out/back_5.stl) | 185 × 154 × 20 | A |
| [out/sarah_1.stl](out/sarah_1.stl) | 229 × 132 × 10 | "S" and "ar". The font's S isn't joined to the a, so it's a separate bit. |
| [out/sarah_2.stl](out/sarah_2.stl) | 221 × 132 × 10 | "ah" |

Everything prints flat with no supports, already oriented as exported:

- **Back pieces** print face up, with the recess on top. Their backs are flat and smooth, for
  tape or Velcro strips. Print them on a smooth sheet if you can: a textured sheet gives tape
  less to grip.
- **"Sarah" pieces** print face down, with the tongue on top, so the front comes out as smooth as
  your print sheet.

Both layers are longer than the bed, so each comes in pieces:

- **Back layer:** it's never cut through a letter. Each piece is one whole letter plus the parts
  of the Sarah backing that touch it. Where the backing bridges two letters, the seam runs along
  the edge of the next letter.
- **"Sarah":** it's cut through a single stroke, at least 25 mm from any back-layer seam. So once
  it's glued on, it splints the seams and the O, P, I and A are held together as one piece.
- **The T** isn't touched by "Sarah", so it's a piece on its own. See [Hanging](#hanging).

### Whole words, to cut yourself

If you'd rather arrange and cut the parts in your slicer or CAD tool, run:

```bash
.venv/Scripts/python sarahtopia-sign/export_words.py
```

It writes TOPIA and "Sarah" as plain, uncut solids to `out/words`. They have none of the backing
copy of "Sarah", recess, tongue or cuts, and use the sizes and thicknesses set in
`sarahtopia_sign.py`:

| File | What it is |
|---|---|
| `topia.stl` | TOPIA, 750 × 161 × 20 mm, lying flat. It's five separate letters. |
| `sarah.stl` | "Sarah", 450 × 132 × 8 mm, lying flat. The S is a separate body. |
| `sarahtopia_words.3mf` | Both words as two objects in their places on the sign, "Sarah" on the front of TOPIA |
| `sarahtopia_words.step` | The same, for CAD tools |

### Fit test first

[out/fit_test_back.stl](out/fit_test_back.stl) and [out/fit_test_sarah.stl](out/fit_test_sarah.stl)
are a 40 mm square of the back layer and the matching piece of "Sarah". Print both. The tongue
should press into the recess with the outlines lined up. If it's tight, raise `CLEARANCE`. If it
wobbles, lower it.

## Assembly

1. Lay the back pieces face up on a flat table in order, O to A pushed together at their seams.
2. Dry-fit both "Sarah" pieces. Their tongues pull the back pieces into line.
3. Glue "Sarah" on: CA (super glue) or 2-part epoxy on the recess floors and the flat areas around
   them. Weight it flat until it sets.

## Hanging

The backs are smooth, so the sign goes up with double-sided mounting tape or Velcro-style strips.
Removable interlocking strips, like Command picture-hanging strips, are the easiest: they let you
pull a letter off and reposition it. Weigh the pieces once they're printed (the whole sign is
likely somewhere around 0.5–1 kg, depending on infill) and check the strips are rated for it.
Use a strip near the top and bottom of each letter, and three on the O and the A.

The O–A part is one rigid piece once "Sarah" is glued on. The T is separate, so it goes up second,
lined up against the P:

- **Height:** the tops and bottoms of the T, P, I and A are level with each other. The O is
  rounded and sticks out 3.5 mm above and below them, so don't line up on the O.
- **Spacing:** it's 200 mm from the right end of the T's crossbar to the left edge of the P.

1. Clean the wall and the backs of the letters with isopropyl alcohol and let them dry.
2. Stick a level strip of painter's tape on the wall where the bottoms of the letters will go. The
   middle of the sign is 34 mm right of the P's left edge, so put that point over the middle of
   the door.
3. Put the strips on the backs. Rest the O–A part on the painter's tape and press each letter
   firmly for about 30 seconds.
4. Rest the T on the tape, 200 mm from the P, and press it on the same way.
5. Peel off the painter's tape. Follow the strip maker's waiting time before you put any load on
   it, or before the door gets slammed.

If you'd rather use screws, set `KEYHOLES = True` and rebuild. Every letter then gets a keyhole
slot for a #8 or 4 mm pan-head screw, all on one level line. The build prints their positions.

## Customising

Every dimension is a parameter at the top of [sarahtopia_sign.py](sarahtopia_sign.py).

| Parameter | Default | What it does |
|---|---|---|
| `SPACE_W`, `SPACE_H` | 30 in, 9 in | The space the sign has to fit |
| `WORD`, `WORD_FONT` | TOPIA, Montserrat Black | The block word and its font file |
| `NAME`, `NAME_FONT` | Sarah, Script MT Bold | The name and its font file |
| `NAME_WIDTH` | 0.6 | Width of the name as a fraction of the word |
| `NAME_SHIFT` | (0, -10) | Moves the name right and up from the middle of the word |
| `BACK_T` | 20 | Back layer thickness |
| `NAME_T` | 8 | Name thickness, not counting the tongue |
| `RECESS_D` | 2 | Depth of the tongue's recess |
| `TONGUE_INSET` | 1.5 | How much smaller the tongue is than the name, all round |
| `CLEARANCE` | 0.2 | Gap all round between the tongue and its recess |
| `BED_X`, `BED_Y` | 250, 210 | Printer bed. Both layers are cut into as many pieces as they need. |
| `JOINT_STAGGER` | 25 | Minimum distance between cuts in the name and seams in the back layer |
| `KEYHOLES` | False | Keyhole slots in the backs for screws. Off leaves the backs smooth. |
| `KEY_*` | | Keyhole slot sizes |

The build prints the piece sizes, the seam and cut positions, the gap to any back piece that
"Sarah" doesn't join to its neighbour, and the keyhole positions when they're on. If you change
the layout, the spacing in [Hanging](#hanging) changes too.

To fill more of the 9 in height, use a condensed font for `WORD_FONT`, such as
`BarlowCondensed-Black.ttf` or `Oswald-Bold.ttf`. Narrower letters can be taller in the same 30 in.

Rebuild and re-render from the repo root:

```bash
.venv/Scripts/python sarahtopia-sign/sarahtopia_sign.py
```

```bash
.venv/Scripts/python sarahtopia-sign/render.py
```

To turn the assembled sign around in 3D (press E for an exploded view):

```bash
.venv/Scripts/python sarahtopia-sign/view.py
```
