"""
Minimal example — draws text and shapes on the configured display.

    INKY_DISPLAY=phat:red .venv/bin/python examples/hello_world.py
"""

import time

from PIL import Image, ImageDraw

from inky_emulator import auto

inky = auto()
img = Image.new("P", (inky.width, inky.height), inky.WHITE)
draw = ImageDraw.Draw(img)

draw.rectangle(
    [0, 0, inky.width - 1, inky.height - 1],
    outline=inky.BLACK,
)
draw.text((8, 8), type(inky).__name__, fill=inky.BLACK)
draw.text((8, 30), "Hello, world!", fill=inky.BLACK)

accent = (
    getattr(inky, "RED", None)
    or getattr(inky, "YELLOW", None)
    or getattr(inky, "ORANGE", None)
)
if accent is not None:
    draw.ellipse(
        [8, inky.height - 40, 48, inky.height - 8],
        fill=accent,
        outline=inky.BLACK,
    )

inky.set_border(inky.BLACK)
inky.set_image(img)
inky.show()

print(f"Showing {type(inky).__name__} ({inky.colour}) — press Ctrl-C to exit.")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
