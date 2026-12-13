# Baroque Applique

A French Baroque-style acanthus-scroll applique (or onlay) for furniture, frames and boxes. It has a
central acanthus bouquet with a bud, big volute scrolls ending in rosettes, an acanthus frond
along the top, and leaves and tendrils along the scrolls. It's an original design in the style of
the resin appliques sold for furniture makeovers. It has a flat back, so you can print it to glue
on directly, or use a print as the master for a silicone mold and cast it in resin.

| Front | Angle |
|---|---|
| ![Front](out/preview_front.png) | ![Angle](out/preview_angle.png) |

It's 240 × 89 mm and 9.8 mm at its tallest point, the centre bud. The stems stand about 4–5 mm
proud. It's one solid piece with openwork between the scrolls.

## Files

| File | What it is |
|---|---|
| [out/applique.stl](out/applique.stl) | **The one to print.** Flat back down, no supports. 300k triangles, closed, one part. |
| [out/applique.blend](out/applique.blend) | The same mesh in Blender, in millimetres, lit and with cameras, to sculpt on |
| [out/heightmap.png](out/heightmap.png) | The relief as a height map (white = tallest), for CNC or other relief tools |

## Printing

It fits the MK4 bed (250 × 210) in one piece. In PrusaSlicer with 0.15 mm layers and PLA, it takes
about 3 hours and 35 g. It's not test-printed yet.

- **Nozzle:** the leaf teeth and the rosette beads are around 1–2 mm. A 0.4 mm nozzle prints them,
  but softly. A **0.25 mm nozzle** with 0.07–0.1 mm layers looks much closer to cast resin. A
  resin (MSLA) printer is better still.
- **Seam:** set the seam to Aligned or Rear, so it doesn't scatter blobs over the leaves.
- **Infill:** 15–20% is plenty. It's a decoration, and thin anyway.
- **Paint:** it looks like the resin pieces once it's primed and painted. Use a coat of filler
  primer, sand it lightly, then chalk paint or a wax finish to match the furniture.

To glue it on, use wood glue or construction adhesive on a flat surface. For a curved surface,
print in TPU or soften PLA in hot water so it can bend to fit.

## Making a silicone mold for resin

A printed mold won't work well. Resin picks up every layer line, and a rigid mold can't release
the curled leaves. Print a **master** instead, and pour a flexible silicone mold over it:

1. **Print the master** as finely as you can (see above).
2. **Smooth it.** Brush on a thin coat of XTC-3D, or use filler primer and sand it. The silicone
   copies every flaw, layer lines included.
3. **Glue the master face up** to a smooth, flat board, with a thin bead of hot glue or
   double-sided tape all round its edge so no silicone creeps underneath.
4. **Build a mold box** around it, 10 mm clear of the master on every side and 10 mm taller than
   it (260 × 110 × 20 mm inside). Foam board and hot glue, or a printed frame, both work.
5. **Pour silicone**: about 550 ml (the box holds 570 ml, less the 40 ml master). Pour from one corner in a thin stream, so the silicone
   flows over the master and pushes air out ahead of it.
   - **Tin-cure silicone** (e.g. OOMOO) is forgiving over prints, paints and primers.
   - **Platinum-cure silicone** (e.g. Mold Star) lasts longer, but sulphur, some primers and
     uncured resin stop it from curing. Test it on a scrap painted the same way first.
6. **Demold** after the cure time, and wash the mold with soap and water.
7. **Cast** with a fast casting resin, or with the plaster, polymer-clay or "mould-it" mixes that
   applique makers use for bendable pieces. A thin mist of mold release helps the first few casts
   come out clean.

## How it's made

[applique.py](applique.py) builds the design in code, the way a carver blocks out a relief:

- Every stem, leaf lobe, tooth and petal is a round-ended **brush stroke** dragged along a smooth
  curve.
- The strokes stack into a height map, and leaf veins are carved back into it.
- The right half is designed, then mirrored.
- Marching cubes turns the height map into a closed mesh with a flat back. A light smoothing
  pass removes the stepping.

[finish_in_blender.py](finish_in_blender.py) then opens the mesh in Blender. It:

- reduces it from about 4 million triangles to 300k with Blender's Decimate, which keeps it closed
- checks that every edge is still closed (manifold)
- exports the STL
- renders the previews with Cycles on stained-wood boards
- saves the `.blend`

To rebuild, run these from the repo root (Blender 4.2 or newer):

```bash
.venv/Scripts/python baroque-applique/applique.py
```

```bash
"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P baroque-applique/finish_in_blender.py
```

The first writes `out/applique_full.ply`, the 100 MB full-resolution mesh, which isn't kept in git.
The second turns it into everything in `out/`.

## Sculpting by hand

Open [out/applique.blend](out/applique.blend), select **Applique** and switch to **Sculpt Mode**.
It's in millimetres.

- **Detail:** to add finer detail, first **Remesh** it (Object Data properties > Remesh, voxel
  size 0.1 mm), or turn on Dyntopo.
- **Brushes:** Draw Sharp and Crease work well for veins, Clay Strips and Inflate for plumper
  lobes, Smooth to soften.
- **Keep the back flat:** turn on X mirror (the design is symmetric), and don't sculpt the
  underside. A mask on the bottom edge helps.
- **Export:** **File > Export > STL**, with **Selection Only** on.

## Customising

The parameters are at the top of [applique.py](applique.py). The composition itself is in
`design()`: each element is one call, with its curve's points in mm, so you can move, add or remove
leaves and scrolls there.

| Parameter | Default | What it does |
|---|---|---|
| `WIDTH` | 240 | Overall width in mm. Everything scales with it, the height too. |
| `RELIEF` | 1.0 | Scales the height only. 0.6 makes a flatter piece that uses less resin. |
| `RES` | 0.15 | Height-map and mesh resolution in mm |
| `SMOOTH` | 0.25 | Softens stroke edges and the creases where strokes meet |
| `MIN_WIDTH` | 2.4 | Thinnest stroke, so the finest tips still print |

If an edit leaves a piece floating, the build warns you, so you can join it before printing.
In `finish_in_blender.py`, `TARGET_TRIANGLES` (300k) sets the STL's detail and size, and `SAMPLES`
sets the render quality.
