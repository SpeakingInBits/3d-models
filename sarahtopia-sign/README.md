# SarahTopia Sign

An above-door sign for a 30 × 9 in space: **TOPIA** in big block letters with **Sarah** in script
set into the front at a 10° slant, in the style of initial-and-name signs. It prints in bed-sized pieces in two
colours, and goes together with hot glue.

| Front | Exploded | Back |
|---|---|---|
| ![Front](out/preview_angle.png) | ![Exploded](out/preview_exploded.png) | ![Back](out/preview_back.png) |

![Above a door](out/preview_on_wall.png)

The finished sign is 750 × 174 mm (29.5 × 6.9 in) and 28 mm deep. TOPIA is as big as the 30 in
width allows; at that width it's 6.3 in tall, so it doesn't use the full 9 in. Sarah is half the
width of TOPIA and tilted 10°, rising to the right, so it covers less of each letter and the word
stays readable. Its S hangs 17 mm below the bottom of the letters, which makes the sign 6.9 in tall
in all.

The sign is two layers:

- **White:** TOPIA joined to a copy of the shape of "Sarah" with a 2.5 mm outline round it. So the
  name has white behind it everywhere, including where it crosses the O's hole and the gaps
  between letters, and a white border round it. A 3 mm pocket the shape of "Sarah" is sunk into
  its front.
- **Pink:** "Sarah" itself. It drops into the pocket on a bead of hot glue and stands 8 mm proud.
  The pocket's walls line it up while the glue sets, and it sits 1 mm above the pocket floor to
  leave room for the glue, so it ends up level.

## Files to print

Designed for a Prusa MK4 printing PETG (not yet test-printed).

| File | Size (mm) | Colour | Notes |
|---|---|---|---|
| [out/back_1.stl](out/back_1.stl) | 142 × 154 × 20 | White | T |
| [out/back_2.stl](out/back_2.stl) | 192 × 174 × 20 | White | O, with the backing for the S |
| [out/back_3.stl](out/back_3.stl) | 227 × 154 × 20 | White | P and I, joined by the backing for "arah" |
| [out/back_4.stl](out/back_4.stl) | 185 × 154 × 20 | White | A |
| [out/sarah_1.stl](out/sarah_1.stl) | 205 × 114 × 10 | Pink | "S" and "ar". The font's S isn't joined to the a, so it's a separate bit. |
| [out/sarah_2.stl](out/sarah_2.stl) | 164 × 129 × 10 | Pink | "ah" |

Everything prints flat with no supports, already oriented as exported:

- **White pieces** print face up, with the pocket on top and the flat back on the bed.
- **Pink pieces** print face down, so Sarah's front comes out as smooth as your print sheet.

Both layers are longer than the bed, so each comes in pieces, with the seams staggered:

- **White:** it's never cut through a letter. Each piece is one whole letter plus the parts of the
  outlined Sarah that touch it. Where the outline bridges two letters, the seam runs along the
  edge of the next letter.
- **Pink:** it's cut through a single stroke, at least 25 mm from any white seam. So once it's
  glued in, it splints the seam, and the O, P and I become one rigid piece.
- **The T and the A** aren't touched by Sarah, so each is a piece on its own. See
  [Hanging](#hanging).

A STEP file of the whole sign for CAD tools is in
[out/sarahtopia_sign.step](out/sarahtopia_sign.step).

### Fit test first

[out/fit_test_back.stl](out/fit_test_back.stl) and [out/fit_test_sarah.stl](out/fit_test_sarah.stl)
are a 40 mm square of the white layer and the matching bit of Sarah. Print both. Sarah should drop
into the pocket with a little play all round and no forcing. If it's tight, raise
`POCKET_CLEARANCE`. If it's very loose, lower it.

## Assembly

Use a high-temperature glue gun and glue sticks for a stronger bond. The glue sets in seconds, so
glue one Sarah piece at a time.

1. **Lay out the white pieces** face up on a flat table: the O and the P–I piece pushed together at
   their seam.
2. **Dry-fit both Sarah pieces** in the pocket. They pull the O and the P–I piece into line. Lift
   them out again.
3. **Glue the white seam.** Run a bead of hot glue along the back of the seam between the O and
   the P, and let it set.
4. **Glue in Sarah.** For one piece, run a bead along the middle of the pocket floor under it. Keep
   the bead away from the walls, so it doesn't squeeze out round the outline. Press the piece in
   until it's level, and hold it for a few seconds. Then do the other piece.

## Hanging

The backs are smooth, so the sign goes up with double-sided mounting tape or Velcro-style strips.
Removable interlocking strips, like Command picture-hanging strips, are the easiest: they let you
pull a piece off and reposition it. Weigh the sign once it's glued (likely somewhere around
0.5–1 kg, depending on infill) and check the strips are rated for it. Use a strip near the top and
bottom of each letter, and three on the O and the A.

The O–I part is one rigid piece once Sarah is glued in. The T and the A are separate, so they go up
after it, lined up against it:

- **Height:** the tops and bottoms of the T, P, I and A are level with each other. The O is
  rounded and sticks out 3.5 mm above and below them, and the white behind the S hangs 17 mm below
  the O, so don't line up on either.
- **Spacing:** it's 200 mm from the right end of the T's crossbar to the left edge of the P, and
  8 mm from the bottom right corner of the I to the bottom left corner of the A.

1. Clean the wall and the backs of the letters with isopropyl alcohol and let them dry.
2. Stick a level strip of painter's tape on the wall where the bottoms of the letters will go,
   with a gap under the O for the S to hang into. The middle of the sign is 34 mm right of the P's
   left edge, so put that point over the middle of the door.
3. Put the strips on the backs. Rest the P and I of the O–I part on the painter's tape and press
   each letter firmly for about 30 seconds.
4. Rest the T on the tape, 200 mm from the P, and the A, 8 mm from the I, and press them on the
   same way.
5. Peel off the painter's tape. Follow the strip maker's waiting time before you put any load on
   it, or before the door gets slammed.

If you'd rather use screws, set `KEYHOLES = True` and rebuild. Every letter then gets a keyhole
slot for a #8 or 4 mm pan-head screw, all on one level line, and the build prints their positions.

## Whole words, to cut yourself

If you'd rather arrange and cut the parts yourself in a slicer or CAD tool, run:

```bash
.venv/Scripts/python sarahtopia-sign/export_words.py
```

It writes TOPIA and "Sarah" as plain, uncut solids to `out/words`, at the sign's size, without the
outline or the pocket:

| File | What it is |
|---|---|
| `topia.stl` | TOPIA, 750 × 161 × 20 mm, lying flat. It's five separate letters. |
| `sarah.stl` | "Sarah", 369 × 165 × 8 mm, lying flat and tilted as on the sign. The S is a separate body. |
| `sarahtopia_words.3mf` | Both words as two objects in their places on the sign, "Sarah" on the front of TOPIA |
| `sarahtopia_words.step` | The same, for CAD tools |

## Customising

Every dimension is a parameter at the top of [sarahtopia_sign.py](sarahtopia_sign.py).

| Parameter | Default | What it does |
|---|---|---|
| `SPACE_W`, `SPACE_H` | 30 in, 9 in | The space the sign has to fit |
| `WORD`, `WORD_FONT` | TOPIA, Montserrat Black | The block word and its font file |
| `NAME`, `NAME_FONT` | Sarah, Script MT Bold | The name and its font file |
| `NAME_WIDTH` | 0.5 | Width of the name as a fraction of the word, before tilting |
| `NAME_ANGLE` | 10 | Tilt of the name in degrees, rising to the right. 0 sets it level. |
| `NAME_SHIFT` | (0, -10) | Moves the name right and up from the middle of the word |
| `BACK_T` | 20 | White layer thickness |
| `NAME_T` | 8 | How far Sarah stands proud of the white layer |
| `OUTLINE_W` | 2.5 | White border round Sarah. It's also the pocket's wall. |
| `POCKET_D` | 3 | Depth of the pocket for Sarah |
| `POCKET_CLEARANCE` | 0.3 | Gap all round between Sarah and the pocket wall |
| `GLUE_GAP` | 1 | Room for the hot glue bead under Sarah |
| `BED_X`, `BED_Y` | 250, 210 | Printer bed. Both layers are cut into as many pieces as they need. |
| `JOINT_STAGGER` | 25 | Minimum distance between cuts in Sarah and seams in the white layer |
| `KEYHOLES` | False | Keyhole slots in the backs for screws. Off leaves the backs smooth. |
| `KEY_*` | | Keyhole slot sizes |
| `STL_TOLERANCE` | 0.05 | How closely the STLs follow the curves. Much finer and the script curves come out with cracks between triangles. |

The build prints the piece sizes, the seam and cut positions, and the gap to any white piece that
Sarah doesn't join to its neighbour. If you change the layout, the spacing in
[Hanging](#hanging) changes too.

To fill more of the 9 in height, use a condensed font for `WORD_FONT`, such as
`BarlowCondensed-Black.ttf` or `Oswald-Bold.ttf`. Narrower letters can be taller in the same 30 in.

Rebuild and re-render from the repo root:

```bash
.venv/Scripts/python sarahtopia-sign/sarahtopia_sign.py
```

```bash
.venv/Scripts/python sarahtopia-sign/render.py
```

To turn the assembled sign around in 3D (press E to lift Sarah out of its pocket):

```bash
.venv/Scripts/python sarahtopia-sign/view.py
```
