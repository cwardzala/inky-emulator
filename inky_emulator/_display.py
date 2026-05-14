from __future__ import annotations

import io
import os
import pickle
import struct
import subprocess
import sys
import threading

from PIL import Image

_ENV_SCALE = int(os.environ.get("INKY_EMULATOR_SCALE", "0")) or None


class EmulatorWindow:
    """Spawns a display-server subprocess and pipes rendered frames to it via stdin."""

    _registry: dict[str, "EmulatorWindow"] = {}
    _lock = threading.Lock()

    @classmethod
    def get_or_create(
        cls,
        key: str,
        width: int,
        height: int,
        scale: int,
        title: str,
    ) -> EmulatorWindow:
        with cls._lock:
            inst = cls._registry.get(key)
            if inst is None or not inst.alive:
                inst = cls(width, height, _ENV_SCALE or scale, title)
                cls._registry[key] = inst
        return inst

    def __init__(self, width: int, height: int, scale: int, title: str) -> None:
        self.width = width
        self.height = height
        self.scale = scale
        self.title = title

        self._proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "inky_emulator._display_server",
                "--width",
                str(width),
                "--height",
                str(height),
                "--scale",
                str(scale),
                "--title",
                title,
            ],
            stdin=subprocess.PIPE,
        )

    @property
    def alive(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    def push(self, image: Image.Image, border_rgb: tuple[int, int, int], status: str) -> None:
        """Send a frame to the display server. Non-blocking."""
        if not self.alive:
            return
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        payload = pickle.dumps((buf.getvalue(), border_rgb, status))
        header = struct.pack(">I", len(payload))
        try:
            assert self._proc.stdin is not None
            self._proc.stdin.write(header + payload)
            self._proc.stdin.flush()
        except (BrokenPipeError, OSError):
            pass
