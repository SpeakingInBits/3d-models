# SarahTopia Sign

A sign for Sarah's room: **TOPIA** in block letters with **Sarah** in script stacked on the front,
on a thin clear backing, in the style of initial-and-name signs. It prints in one piece on a Prusa
MK4, in three colours with two colour changes, so there's nothing to glue.

| Front | On the wall |
|---|---|
| ![Front](out/preview_angle.png) | ![Above a door](out/preview_on_wall.png) |

It's 240 × 59 mm (9.4 × 2.3 in) and 11 mm thick: as big as the MK4's bed allows. The picture on
the right shows that size against a 30 in space above a door.

The sign is one solid in three bands, bottom to top:

| Band | Thickness | Colour | What it is |
|---|---|---|---|
| Backing | 2 mm | Clear | A rounded rectangle behind everything, holding all the letters together |
| Letters | 6 mm | White | TOPIA, joined to a copy of the shape of "Sarah", so the name has white behind it everywhere, including where it crosses the O's hole and the gaps between letters |
| Name | 3 mm | Pink | "Sarah" |

## Printing

Designed for a Prusa MK4 (not yet test-printed). Open
**[out/sarahtopia_sign.3mf](out/sarahtopia_sign.3mf)** in PrusaSlicer. It has the colour changes
and the layer height built in, on top of whatever print and filament presets you select.

| Setting in the 3MF | Value | Why |
|---|---|---|
| Layer height | 0.2 mm | Each band is a whole number of layers, so each colour change lands right at a band's top |
| Colour change 1 | Before the 2.2 mm layer | Clear backing, then white letters |
| Colour change 2 | Before the 8.2 mm layer | White letters, then pink "Sarah" |

1. Load the clear filament and start the print. It prints back down, with no supports.
2. At 2.2 mm the printer pauses: swap to white, purge until the colour runs clean, and continue.
3. At 8.2 mm it pauses again: swap to pink and continue.

Sliced with Original Prusa MK4 Input Shaper 0.4 nozzle, 0.15mm STRUCTURAL and Generic PETG, it
takes about 2 h 20 min and 58 g. The preview in PrusaSlicer shows the clear band as light blue.
The real colours are whatever you load.

Printed clear PETG comes out frosted rather than glass-clear, and thin like this it reads as a
faint haze. For the clearest backing, print on a smooth sheet. The side against the plate goes
against the wall.

[out/sarahtopia_sign.stl](out/sarahtopia_sign.stl) is the bare shape for other slicers. Slice it
at 0.2 mm layers and add colour changes at the first layers above 2 mm and 8 mm. A STEP file for
CAD tools is in [out/sarahtopia_sign.step](out/sarahtopia_sign.step).

## Hanging

The back is flat, so it goes up with double-sided mounting tape or a couple of small Velcro-style
strips. Clean the wall and the back with isopropyl alcohol first.

## Whole words, to cut yourself

If you'd rather arrange or cut the words yourself in a slicer or CAD tool, run:

```bash
.venv/Scripts/python sarahtopia-sign/export_words.py
```

It writes TOPIA and "Sarah" as plain solids to `out/words`, at the same size and thicknesses as
the sign, without the backing or the copy of "Sarah" behind the name:

| File | What it is |
|---|---|
| `topia.stl` | TOPIA, 230 × 49 × 6 mm, lying flat. It's five separate letters. |
| `sarah.stl` | "Sarah", 138 × 41 × 3 mm, lying flat. The S is a separate body. |
| `sarahtopia_words.3mf` | Both words as two objects in their places on the sign, "Sarah" on the front of TOPIA |
| `sarahtopia_words.step` | The same, for CAD tools |

## Customising

Every dimension is a parameter at the top of [sarahtopia_sign.py](sarahtopia_sign.py).

| Parameter | Default | What it does |
|---|---|---|
| `WORD`, `WORD_FONT` | TOPIA, Montserrat Black | The block word and its font file |
| `NAME`, `NAME_FONT` | Sarah, Script MT Bold | The name and its font file |
| `NAME_WIDTH` | 0.6 | Width of the name as a fraction of the word |
| `NAME_SHIFT` | (0, -0.06) | Moves the name right and up, as fractions of the word's height |
| `BED_X`, `BED_Y` | 250, 210 | Printer bed. The sign is made as big as fits. |
| `BED_MARGIN` | 5 | Kept clear at the edges of the bed |
| `BACKING_T` | 2 | Clear backing thickness |
| `BACK_T` | 6 | White letter thickness |
| `NAME_T` | 3 | Pink name thickness |
| `BACKING_MARGIN` | 5 | How far the backing reaches past the lettering on every side |
| `BACKING_CORNER_R` | 4 | Backing corner radius |
| `LAYER_H` | 0.2 | Layer height in the 3MF. Each thickness above must be a whole number of layers. |
| `STL_TOLERANCE` | 0.05 | How closely the mesh follows the curves. Much finer and the script curves come out with cracks between triangles. |

The build prints the sign's size and the heights of the two colour changes.

Rebuild and re-render from the repo root:

```bash
.venv/Scripts/python sarahtopia-sign/sarahtopia_sign.py
```

```bash
.venv/Scripts/python sarahtopia-sign/render.py
```

To turn the sign around in 3D:

```bash
.venv/Scripts/python sarahtopia-sign/view.py
```
