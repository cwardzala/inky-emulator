from __future__ import annotations

import os

from ._inky import InkyImpression, InkyPHAT, InkyWHAT

_HELP = (
    "Set the INKY_DISPLAY environment variable to specify which display to emulate.\n"
    "Examples:\n"
    "  INKY_DISPLAY=phat:red\n"
    "  INKY_DISPLAY=what:yellow\n"
    "  INKY_DISPLAY=impression:7.3\n"
    "\n"
    "If INKY_DISPLAY is unset, the real inky library is used (hardware auto-detect)."
)


def auto(display: str | None = None) -> object:
    """Return a display instance.

    If ``display`` or ``INKY_DISPLAY`` is set, return an emulator.
    Otherwise delegate to ``inky.auto.auto()`` for real hardware detection.
    """
    spec = display or os.environ.get("INKY_DISPLAY", "").strip()

    if not spec:
        try:
            from inky.auto import auto as _hw_auto

            return _hw_auto()
        except ImportError as exc:
            raise RuntimeError(
                "INKY_DISPLAY is not set and the inky library is not installed.\n"
                + _HELP
            ) from exc

    parts = [p.strip() for p in spec.lower().split(":", 1)]
    kind = parts[0]
    variant = parts[1] if len(parts) > 1 else None

    if kind == "phat":
        return InkyPHAT(variant or "black")
    if kind == "what":
        return InkyWHAT(variant or "black")
    if kind == "impression":
        size = float(variant) if variant else 7.3
        return InkyImpression(size)

    raise ValueError(f"Unknown display type {spec!r}.\n{_HELP}")
