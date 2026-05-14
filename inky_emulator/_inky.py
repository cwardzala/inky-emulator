from __future__ import annotations

import datetime

from PIL import Image

from ._display import EmulatorWindow

# RGB values for each colour variant, keyed by palette index
_COLOUR_RGB: dict[str, dict[int, tuple[int, int, int]]] = {
    "black": {
        0: (255, 255, 255),
        1: (0, 0, 0),
    },
    "red": {
        0: (255, 255, 255),
        1: (0, 0, 0),
        2: (220, 0, 0),
    },
    "yellow": {
        0: (255, 255, 255),
        1: (0, 0, 0),
        2: (225, 200, 0),
    },
    "multi": {
        0: (0, 0, 0),  # BLACK
        1: (255, 255, 255),  # WHITE
        2: (0, 128, 50),  # GREEN
        3: (30, 100, 220),  # BLUE
        4: (220, 0, 0),  # RED
        5: (230, 200, 0),  # YELLOW
        6: (220, 120, 0),  # ORANGE
        7: (255, 255, 255),  # CLEAN
    },
}


def _flat_palette(mapping: dict[int, tuple[int, int, int]]) -> list[int]:
    """Build a 768-entry list suitable for PIL Image.putpalette()."""
    flat = [255] * 768
    for idx, (r, g, b) in mapping.items():
        flat[idx * 3 : idx * 3 + 3] = [r, g, b]
    return flat


class _InkyBase:
    WHITE: int
    BLACK: int
    WIDTH: int
    HEIGHT: int
    _DEFAULT_SCALE: int = 2

    def __init__(
        self,
        colour: str,
        width: int,
        height: int,
        scale: int,
        label: str,
    ) -> None:
        self.colour = colour
        self.width = width
        self.height = height
        self.resolution = (width, height)
        self._scale = scale
        self._label = label
        self._rgb_map = _COLOUR_RGB[colour]
        self._palette_flat = _flat_palette(self._rgb_map)
        self._border: int = self.WHITE
        self._buf: Image.Image = Image.new("P", (width, height), 0)
        self._window: EmulatorWindow | None = None

    def setup(self) -> None:
        """No-op: no GPIO to initialise in the emulator."""

    def set_border(self, colour: int) -> None:
        self._border = colour

    def set_image(self, image: Image.Image) -> None:
        self._buf = image.copy()

    def set_pixel(self, x: int, y: int, v: int) -> None:
        if self._buf.mode != "P":
            self._buf = self._buf.convert("P")
        self._buf.putpixel((x, y), v)

    def show(self, busy_wait: bool = True) -> None:
        win = EmulatorWindow.get_or_create(
            key=self._label,
            width=self.width,
            height=self.height,
            scale=self._scale,
            title=self._label,
        )
        border_rgb = self._rgb_map.get(self._border, (255, 255, 255))
        status = f"Updated {datetime.datetime.now():%H:%M:%S}"
        win.push(self._to_rgb(), border_rgb, status)

    def _to_rgb(self) -> Image.Image:
        img = self._buf
        if img.mode == "P":
            out = img.copy()
            out.putpalette(self._palette_flat)
            return out.convert("RGB")
        if img.mode == "RGB":
            return img.copy()
        return img.convert("RGB")


class InkyPHAT(_InkyBase):
    """212×104 Inky pHAT emulator. colour: 'black', 'red', or 'yellow'."""

    WHITE = 0
    BLACK = 1
    RED = 2
    YELLOW = 2

    WIDTH = 212
    HEIGHT = 104
    _DEFAULT_SCALE = 3

    def __init__(self, colour: str = "black") -> None:
        if colour not in ("black", "red", "yellow"):
            raise ValueError(
                f"Unknown colour {colour!r}. Valid: 'black', 'red', 'yellow'"
            )
        super().__init__(
            colour=colour,
            width=self.WIDTH,
            height=self.HEIGHT,
            scale=self._DEFAULT_SCALE,
            label=f"Inky pHAT ({colour})",
        )


class InkyWHAT(_InkyBase):
    """400×300 Inky wHAT emulator. colour: 'black', 'red', or 'yellow'."""

    WHITE = 0
    BLACK = 1
    RED = 2
    YELLOW = 2

    WIDTH = 400
    HEIGHT = 300
    _DEFAULT_SCALE = 2

    def __init__(self, colour: str = "black") -> None:
        if colour not in ("black", "red", "yellow"):
            raise ValueError(
                f"Unknown colour {colour!r}. Valid: 'black', 'red', 'yellow'"
            )
        super().__init__(
            colour=colour,
            width=self.WIDTH,
            height=self.HEIGHT,
            scale=self._DEFAULT_SCALE,
            label=f"Inky wHAT ({colour})",
        )


class InkyImpression(_InkyBase):
    """Multi-colour Inky Impression emulator. size: 4, 5.7, or 7.3 (inches)."""

    BLACK = 0
    WHITE = 1
    GREEN = 2
    BLUE = 3
    RED = 4
    YELLOW = 5
    ORANGE = 6
    CLEAN = 7

    _SIZES: dict[float, tuple[int, int]] = {
        4.0: (640, 400),
        5.7: (600, 448),
        7.3: (800, 480),
    }
    _DEFAULT_SCALE = 1

    def __init__(self, size: float = 7.3) -> None:
        dims = self._SIZES.get(float(size))
        if dims is None:
            raise ValueError(f"Unknown size {size!r}. Valid: {list(self._SIZES)}")
        w, h = dims
        super().__init__(
            colour="multi",
            width=w,
            height=h,
            scale=self._DEFAULT_SCALE,
            label=f'Inky Impression {size}"',
        )
        self.WIDTH = w
        self.HEIGHT = h
