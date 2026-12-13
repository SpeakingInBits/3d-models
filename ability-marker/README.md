# Ability Used Marker

A small marker for the trading card game: a rounded-corner plate with a raised rim and raised
"Ability Used" text. Set it on a card once its once-per-turn ability has been used.

| Top | Angle |
|---|---|
| ![Top](out/preview_top.png) | ![Angle](out/preview_angle.png) |

It's 50 × 15 × 3 mm, the same size as the popular Printables marker it's modelled on. This version
has true circular 5 mm corners and a softly rounded top edge.

## Files to print

Designed for a Prusa MK4 printing PLA or PETG (not yet test-printed).

| File | Notes |
|---|---|
| [out/marker.3mf](out/marker.3mf) | **Use this one in PrusaSlicer.** Ironing, top-surface settings, 0.2 mm layers and the colour change are built in. Print flat, text up, no supports. |
| [out/marker.stl](out/marker.stl) | The bare shape, for other slicers |

A STEP file for other CAD tools is in [out/ability_marker.step](out/ability_marker.step).

The rim and text stand 2 mm above a 1 mm floor, and their tops are level. The 3MF pauses for a
filament swap before the 1.2 mm layer, so the floor prints in the first colour and the rim and
text in the second, as in the previews. See **[PRINTING.md](PRINTING.md)** for what the 3MF sets,
printing a full plate, and tips for a smooth top.

## Customising

Every dimension is a parameter at the top of [ability_marker.py](ability_marker.py).

| Parameter | Default | What it does |
|---|---|---|
| `MARKER_W`, `MARKER_H` | 50, 15 | Length and width |
| `CORNER_R` | 5 | Corner radius seen from above. 7.5 (half of `MARKER_H`) gives fully round ends. |
| `FLOOR_T` | 1 | Floor thickness. It's also the height of the colour change. |
| `RELIEF` | 2 | How far the rim and text stand above the floor |
| `RIM_W` | 1.6 | Rim width |
| `EDGE_R` | 0.6 | Rounding along the top outer edge. 0 gives a square edge. |
| `TEXT` | Ability Used | The text. It's sized to fill the space inside the rim. |
| `FONT` | Century Gothic Bold | Font file for the text |
| `TEXT_MARGIN` | 1.6 | Clear floor kept between the text and the rim |
| `LAYER_H` | 0.2 | Layer height set in the 3MF. `FLOOR_T` must be a whole number of layers. |
| `SLICER_SETTINGS` | | The PrusaSlicer object settings written into the 3MF |

Rebuild and re-render from the repo root:

```bash
.venv/Scripts/python ability-marker/ability_marker.py
```

```bash
.venv/Scripts/python ability-marker/render.py
```
