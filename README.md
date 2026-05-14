# inky-emulator

A local desktop emulator for [Pimoroni Inky](https://github.com/pimoroni/inky) e-ink displays. Drop it in place of the real `inky` library during development — no Raspberry Pi required.

Each emulated display opens as a Tkinter window with accurate dimensions, colour palette, and border colour.

---

## Requirements

- Python 3.8+
- [Pillow](https://python-pillow.org/) (installed automatically)
- `tkinter` — must be installed separately on macOS:

```bash
brew install python-tk@3.XX   # match your Python version, e.g. python-tk@3.14
```

On Linux install `python3-tk` via your package manager.

---

## Installation

```bash
pip install inky-emulator
```

Or from source:

```bash
git clone https://github.com/your-username/inky-emulator
cd inky-emulator
pip install -e .
```

---

## Quick start

### Using `auto()` (recommended)

Set `INKY_DISPLAY` to describe your hardware, then call `auto()` — the same pattern as the real `inky.auto`:

```python
from inky_emulator import auto

inky = auto()
```

```bash
INKY_DISPLAY=phat:red python my_script.py
```

### Explicit class

```python
from inky_emulator import InkyPHAT, InkyWHAT, InkyImpression

inky = InkyPHAT("red")
inky = InkyWHAT("yellow")
inky = InkyImpression(7.3)
```

---

## Supported displays

### Inky pHAT — `InkyPHAT`

| Property | Value |
|---|---|
| Resolution | 212 × 104 px |
| Default scale | 3× (636 × 312 window) |
| Colours | `black`, `red`, `yellow` |

```python
InkyPHAT("red")
```

`INKY_DISPLAY` strings: `phat:black`, `phat:red`, `phat:yellow`

Palette constants: `WHITE = 0`, `BLACK = 1`, `RED = 2` / `YELLOW = 2`

---

### Inky wHAT — `InkyWHAT`

| Property | Value |
|---|---|
| Resolution | 400 × 300 px |
| Default scale | 2× (800 × 600 window) |
| Colours | `black`, `red`, `yellow` |

```python
InkyWHAT("black")
```

`INKY_DISPLAY` strings: `what:black`, `what:red`, `what:yellow`

Palette constants: `WHITE = 0`, `BLACK = 1`, `RED = 2` / `YELLOW = 2`

---

### Inky Impression — `InkyImpression`

| Size | Resolution | Default scale | Window |
|---|---|---|---|
| 4" | 640 × 400 px | 1× | 640 × 400 |
| 5.7" | 600 × 448 px | 1× | 600 × 448 |
| 7.3" | 800 × 480 px | 1× | 800 × 480 |

```python
InkyImpression(7.3)   # default
InkyImpression(5.7)
InkyImpression(4)
```

`INKY_DISPLAY` strings: `impression:4`, `impression:5.7`, `impression:7.3`

Palette constants:

| Constant | Value |
|---|---|
| `BLACK` | 0 |
| `WHITE` | 1 |
| `GREEN` | 2 |
| `BLUE` | 3 |
| `RED` | 4 |
| `YELLOW` | 5 |
| `ORANGE` | 6 |
| `CLEAN` | 7 |

---

## API

All display classes share the same interface as the real `inky` library:

```python
inky.set_image(image)       # PIL Image (mode "P" with palette indices, or "RGB")
inky.set_border(colour)     # pass a colour constant, e.g. inky.RED
inky.show()                 # render the frame
inky.set_pixel(x, y, v)    # set a single pixel
inky.setup()                # no-op (GPIO not needed)

inky.width                  # int
inky.height                 # int
inky.colour                 # str — "black", "red", "yellow", or "multi"
inky.resolution             # (width, height)
```

### Drawing with Pillow

Create a palette-mode image using the display's colour constants as pixel values:

```python
from PIL import Image, ImageDraw

img = Image.new("P", (inky.width, inky.height), inky.WHITE)
draw = ImageDraw.Draw(img)
draw.text((4, 4), "Hello", fill=inky.BLACK)
draw.rectangle([0, 0, 40, 20], fill=inky.RED, outline=inky.BLACK)

inky.set_image(img)
inky.set_border(inky.RED)
inky.show()
```

---

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `INKY_DISPLAY` | — | Display to emulate. Format: `type:variant` (see above). Required for `auto()`. |
| `INKY_EMULATOR_SCALE` | per-display | Override the window scale factor for all displays. E.g. `INKY_EMULATOR_SCALE=2`. |

---

## Running the example

```bash
INKY_DISPLAY=phat:red python examples/hello_world.py
INKY_DISPLAY=what:yellow python examples/hello_world.py
INKY_DISPLAY=impression:7.3 python examples/hello_world.py
```

---

## Using alongside real hardware

### The problem

Without a shim you'd need to change imports whenever you move code between your dev machine and a Raspberry Pi:

```python
# dev machine
from inky_emulator import InkyPHAT

# Raspberry Pi
from inky import InkyPHAT
```

That's a manual step that will eventually be forgotten and break a deploy.

### The solution: a shim module

Add a single file called `display.py` to your project. It lives next to your scripts and is committed to version control. **Your scripts import from it instead of from `inky` or `inky_emulator` directly** — they never need to change.

```python
# display.py
import os

if os.environ.get("INKY_DISPLAY"):
    from inky_emulator import auto, InkyPHAT, InkyWHAT, InkyImpression
else:
    from inky.auto import auto
    from inky import InkyPHAT, InkyWHAT, InkyImpression
```

The routing rule is simple: `INKY_DISPLAY` set means emulator, unset means real hardware.

### Project layout

```
my-project/
├── display.py          ← shim (committed, never edited)
├── my_script.py
├── another_script.py
└── requirements/
    ├── base.txt        ← inky
    └── dev.txt         ← inky-emulator
```

### Importing from the shim

```python
# my_script.py
from display import auto

inky = auto()
```

Or if you instantiate display classes directly:

```python
from display import InkyPHAT

inky = InkyPHAT("red")
```

Either way the same line of code runs on both your laptop and the Pi.

### How `auto()` routes

| `INKY_DISPLAY` set? | Environment | Result |
|---|---|---|
| Yes (`phat:red`) | Dev machine | Emulator window opens |
| No | Raspberry Pi | Real `inky.auto.auto()` reads the EEPROM |
| No | Dev machine | Error — install `inky` or set `INKY_DISPLAY` |

### Dev machine setup

Set `INKY_DISPLAY` once in a `.env` file at the root of your project and load it in your shell, or use a tool like [`python-dotenv`](https://github.com/theskumar/python-dotenv):

```bash
# .env  (add to .gitignore if it contains secrets, otherwise commit it)
INKY_DISPLAY=phat:red
```

```bash
# .gitignore
.env
```

Then either source it manually or use a runner that loads `.env` automatically (e.g. `direnv`, `dotenv`):

```bash
export $(cat .env | xargs) && python my_script.py
# or with direnv: just cd into the project
```

### Production (Raspberry Pi) setup

`INKY_DISPLAY` should not be set. The shim falls through to the real `inky` library, which detects the attached display from its EEPROM:

```bash
pip install inky
python my_script.py
```

### Dependency setup

Install `inky-emulator` only in development, `inky` only in production:

```
# requirements/base.txt
inky

# requirements/dev.txt
-r base.txt
inky-emulator
```

Or with `pyproject.toml`:

```toml
[project]
dependencies = ["inky"]

[project.optional-dependencies]
dev = ["inky-emulator"]
```

```bash
pip install -e ".[dev]"   # dev machine
pip install -e .           # Raspberry Pi
```
