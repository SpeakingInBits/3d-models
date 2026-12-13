# SarahTopia Sign

An above-door sign for a 30 × 9 in space: **TOPIA** in big block letters with **Sarah** in script
stacked on the front, in the style of initial-and-name signs, all on a thin clear backing.

The sign is three layers in three colours:

- **The clear backing** is a thin rectangle behind everything. It holds every letter in place, so
  the whole sign goes up as one piece. Hidden dowels line each letter up on it.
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

The finished sign is 760 × 171 mm (29.9 × 6.7 in) and 30 mm deep: 2 mm of backing, 20 mm of
letters and 8 mm of "Sarah". TOPIA is as big as the 30 in width allows; at that width it's 6.3 in
tall, so the sign doesn't use the full 9 in.

## Files to print

Designed for a Prusa MK4 printing PETG (not yet test-printed). Each layer is its own set of prints
in its own colour, so there are no colour changes mid-print: for example clear backing, white
letters and pink "Sarah".

| File | Size (mm) | Colour | Notes |
|---|---|---|---|
| [out/backing_1.stl](out/backing_1.stl) | 207 × 171 × 2 | Clear | Left end, behind the T and part of the O |
| [out/backing_2.stl](out/backing_2.stl) | 190 × 171 × 2 | Clear | |
| [out/backing_3.stl](out/backing_3.stl) | 163 × 171 × 2 | Clear | |
| [out/backing_4.stl](out/backing_4.stl) | 199 × 171 × 2 | Clear | Right end |
| [out/back_1.stl](out/back_1.stl) | 142 × 154 × 20 | White | T |
| [out/back_2.stl](out/back_2.stl) | 192 × 161 × 20 | White | O, with the backing for the S |
| [out/back_3.stl](out/back_3.stl) | 163 × 154 × 20 | White | P, with the backing for "ar" |
| [out/back_4.stl](out/back_4.stl) | 83 × 154 × 20 | White | I, with the backing for "a" |
| [out/back_5.stl](out/back_5.stl) | 185 × 154 × 20 | White | A |
| [out/sarah_1.stl](out/sarah_1.stl) | 229 × 132 × 10 | Pink | "S" and "ar". The font's S isn't joined to the a, so it's a separate bit. |
| [out/sarah_2.stl](out/sarah_2.stl) | 221 × 132 × 10 | Pink | "ah" |

You'll also need about 70 mm of **1.75 mm filament** for the ten dowels. Any colour works, since
they're hidden.

Everything prints flat with no supports, already oriented as exported:

- **Backing pieces** print face down: the side that faces the room is on the bed, so it comes out
  as glossy as your print sheet. For the clearest result, print them on a smooth sheet with 100%
  infill, aligned rectilinear or monotonic lines, slow speed, and no ironing. Printed clear PETG
  comes out frosted, not glass-clear. Thin like this, it reads as a faint haze on the wall.
- **Back pieces** print face up, with the recess on top and the dowel holes underneath.
- **"Sarah" pieces** print face down, with the tongue on top, so the front comes out as smooth as
  your print sheet.

All three layers are longer than the bed, so each comes in pieces, with the seams staggered so
each layer splints the one next to it:

- **Back layer:** it's never cut through a letter. Each piece is one whole letter plus the parts
  of the Sarah backing that touch it. Where the backing bridges two letters, the seam runs along
  the edge of the next letter.
- **"Sarah":** it's cut through a single stroke, at least 25 mm from any back-layer seam, so it
  splints those seams.
- **Clear backing:** it's cut in straight lines behind the O, the P and the I, at least 20 mm
  inside each letter, so the letters splint its seams. The seams show as faint lines in the clear
  above and below those letters.

### Fit test first

[out/fit_test_back.stl](out/fit_test_back.stl) and [out/fit_test_sarah.stl](out/fit_test_sarah.stl)
are a 40 mm square of the back layer and the matching piece of "Sarah". Print both. The tongue
should press into the recess with the outlines lined up. If it's tight, raise `CLEARANCE`. If it
wobbles, lower it.

### Whole words, to cut yourself

If you'd rather arrange and cut the parts in your slicer or CAD tool, run:

```bash
.venv/Scripts/python sarahtopia-sign/export_words.py
```

It writes TOPIA and "Sarah" as plain, uncut solids to `out/words`. They have none of the backing
copy of "Sarah", recess, tongue, dowel holes or cuts, and use the sizes and thicknesses set in
`sarahtopia_sign.py`:

| File | What it is |
|---|---|
| `topia.stl` | TOPIA, 750 × 161 × 20 mm, lying flat. It's five separate letters. |
| `sarah.stl` | "Sarah", 450 × 132 × 8 mm, lying flat. The S is a separate body. |
| `sarahtopia_words.3mf` | Both words as two objects in their places on the sign, "Sarah" on the front of TOPIA |
| `sarahtopia_words.step` | The same, for CAD tools |

## Assembly

Each letter has two 2 mm dowel holes in its back, and the backing has matching holes right
through it. The holes are all behind solid letter, so they don't show through the clear.

1. **Cut the dowels.** Cut ten 6.5 mm lengths of 1.75 mm filament. Each one goes 5 mm into a letter
   and 1.5 mm into the 2 mm backing, so it stops short of the wall side.
2. **Fit the dowels in the letters.** Push two into the back of each letter with a drop of CA
   (super glue). If a hole is tight, run a 2 mm drill bit through it by hand.
3. **Lay out the backing.** Put the backing pieces face up (glossy side up) on a flat table, in
   order, with their straight edges butted together.
4. **Dry-fit the letters.** Each letter's dowels drop into the matching holes, which puts every
   letter, the T included, exactly in place.
5. **Glue the letters down.** Lift each letter, put CA or 2-part epoxy on its back, keeping the
   glue a few millimetres in from the edges so none squeezes out where it would show through the
   clear, and press it back onto its dowels.
6. **Glue "Sarah" on.** Dry-fit both pieces, whose tongues drop into the recesses, then glue them
   with CA or epoxy on the recess floors and the flat areas around them. Weight the whole sign
   flat until it sets.

## Hanging

The backing's back is smooth, so the finished sign goes up in one piece with double-sided mounting
tape or Velcro-style strips. Removable interlocking strips, like Command picture-hanging strips,
are the easiest. Weigh the sign once it's assembled (likely somewhere around 0.5–1 kg, depending
on infill) and check the strips are rated for it. Put the strips behind the letters, where the
clear backing hides them, spread along the whole length, top and bottom.

1. Clean the wall and the back of the backing with isopropyl alcohol and let them dry.
2. Stick a level strip of painter's tape on the wall where the bottom edge of the backing will go.
3. Put the strips on the back. Rest the sign on the painter's tape, centred over the door, and
   press it firmly along its whole length for about 30 seconds.
4. Peel off the painter's tape. Follow the strip maker's waiting time before you put any load on
   it, or before the door gets slammed.

For screws instead, set `BACKING_T = 0` and `KEYHOLES = True` and rebuild. Without the backing,
every letter gets a keyhole slot for a #8 or 4 mm pan-head screw, all on one level line, and the
build prints their positions.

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
| `BACKING_T` | 2 | Clear backing thickness. 0 leaves the backing out. |
| `BACKING_MARGIN` | 5 | How far the backing reaches past the lettering on every side |
| `BACKING_CORNER_R` | 6 | Backing corner radius |
| `BACKING_CUT_MARGIN` | 20 | How far inside a letter each backing cut has to be |
| `DOWEL_D`, `DOWEL_DEPTH` | 2, 5 | Dowel hole diameter, and depth into the letters |
| `DOWEL_WALL` | 3 | Minimum plastic around a dowel hole |
| `BED_X`, `BED_Y` | 250, 210 | Printer bed. Every layer is cut into as many pieces as it needs. |
| `JOINT_STAGGER` | 25 | Minimum distance between cuts in the name and seams in the back layer |
| `KEYHOLES` | False | Keyhole slots in the backs for screws, only without the backing |
| `KEY_*` | | Keyhole slot sizes |
| `STL_TOLERANCE` | 0.05 | How closely the STLs follow the curves. Much finer and the script curves come out with cracks between triangles. |

The build prints the piece sizes, the seam and cut positions, and the number of dowel holes.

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
