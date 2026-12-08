# Printing the Ability Used Marker

## Use the 3MF, not the STL

[out/marker.3mf](out/marker.3mf) has the print settings and the colour change built in. Open it
in PrusaSlicer and it's ready to slice. An STL can only hold the shape, so with
[out/marker.stl](out/marker.stl) you'd set all of this by hand.

The settings in the 3MF are **object settings**: they change this marker only, on top of whatever
print, filament and printer presets you have selected. Your presets aren't replaced. In
PrusaSlicer they show under the object in the right-hand list. Click it to see or change them.

Checked by slicing with Original Prusa MK4 Input Shaper 0.4 nozzle, 0.15mm STRUCTURAL and Generic
PETG: about 8 minutes and 1.6 g per marker.

## What the 3MF sets

| Setting | Value | Why |
|---|---|---|
| Layer height | 0.2 mm | The 1 mm floor is exactly 5 layers, so the colour change lands right at its top |
| Ironing | On, **Topmost surface only** | Smooths the tops of the rim and text |
| Ironing flow | 15% | PrusaSlicer's default. Raise to 18–20% if you see ridges, lower to 10–12% if letter edges look blobby. |
| Ironing spacing | 0.1 mm | PrusaSlicer's default |
| Ironing speed | 15 mm/s | PrusaSlicer's default |
| Top fill pattern | Monotonic | All top lines run one way, so the top looks even before ironing |
| Top solid infill speed | 40 mm/s | Slower, so the last layer lays down flat |
| Top solid layers | 5 | A solid, flat base for ironing |
| Colour change | Before the 1.2 mm layer | Floor in the first colour, rim and text in the second |

Fan speed and temperatures belong to your filament preset, so they aren't in the 3MF. Leave them
at the filament profile's defaults. PETG profiles keep the fan lower than PLA on purpose.

## Printing more than one

1. Open `marker.3mf`.
2. Right-click the marker → **Set number of instances** (or press **+**) and add as many as you
   want. Copies keep the settings.
3. Press **A** to arrange them, then slice. The one colour change covers the whole plate.

## The colour change

When the printer reaches 1.2 mm it pauses and asks for the filament swap. Unload, load the second
colour, purge until the colour runs clean, and continue. The 3MF shows the second colour as off
white in PrusaSlicer's preview. The real colour is whatever you load.

For a single-colour marker, open the preview, hover over the colour-change marker on the layer
slider, and click the **×** to remove it.

## The rounded top edge

Ironing only smooths flat surfaces. The 0.6 mm rounding along the top outer edge still shows
small steps at 0.2 mm layers. If you want that edge as smooth as the top:

- Set `EDGE_R = 0` in [ability_marker.py](ability_marker.py) for a crisp square edge, and rebuild.
- Or, in PrusaSlicer, select the marker and use **Variable layer height** to make only the top
  0.6 mm finer. Keep the first 1.2 mm at 0.2 mm layers, so the colour change still lands where
  it should.

## Other tips

- **Plate:** a smooth PEI or satin sheet gives a nicer bottom face than a textured sheet.
- **Matte PLA** hides top lines well, if you'd rather skip ironing. Turn it off in the object's
  settings.
- **Other slicers** (Bambu Studio, OrcaSlicer, Cura) won't read PrusaSlicer's object settings.
  Use the values in the table above, with the colour change added at the first layer above
  1.0 mm.
