# 3D Models

Parametric, 3D-printable models written in Python with [build123d](https://github.com/gumyr/build123d).
Each model lives in its own folder with its source script, ready-to-print STLs and preview renders.

| Model | Description |
|---|---|
| [ability-marker](ability-marker/) | Rounded-corner "Ability Used" marker for the trading card game, with a raised rim and text for a two-colour print |
| [aquarium-planter](aquarium-planter/) | Planter with a perforated feeding cup and a slotted plant basket, on hooks or in a two-piece tray that rests on a framed tank's inner lip |
| [aquarium-basket](aquarium-basket/) | Grid-walled plant basket, like a dishwasher cutlery basket, with built-in hooks; two hang side by side along a framed tank's end wall |
| [tip-cup-jar](tip-cup-jar/) | Coffee-cup tip jar with a screw-on coin-slot lid and recessed sticker spots |
| [baroque-applique](baroque-applique/) | French Baroque-style acanthus-scroll applique with a flat back, to print or to use as a master for a silicone mold; finished in Blender |
| [phone-stand](phone-stand/) | Charging stand for an iPhone 14 Pro Max on MagSafe with an Apple Watch charger pad |
| [sarahtopia-sign](sarahtopia-sign/) | 30 in above-door sign: TOPIA block letters with "Sarah" in script set into a pocket on the front, in bed-sized pieces joined with hot glue |
| [sticker-stand](sticker-stand/) | Double-sided upside-down T desktop stand with four recessed sticker spots on each side |

## Setup

Requires Python 3.12 (Windows commands shown).

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```

Then run a model's script from the repo root, for example:

```bash
.venv/Scripts/python tip-cup-jar/tip_cup.py
```

## Configurator

To change a model's parameters in millimetres or inches without editing its script, and turn the
result around in 3D, use the [configurator](configurator/) app. Install it from the
[latest release](https://github.com/SpeakingInBits/3d-models/releases/latest), and it keeps itself up
to date. Or run it from source:

```bash
.venv/Scripts/python configurator/app.py
```
