"""
Display server — run as a subprocess by EmulatorWindow.
Reads length-prefixed pickled frames from stdin, renders them in Tkinter.
"""

from __future__ import annotations

import argparse
import io
import pickle
import platform
import queue
import struct
import sys
import threading

_BORDER_PX = 6


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, required=True)
    ap.add_argument("--height", type=int, required=True)
    ap.add_argument("--scale", type=int, required=True)
    ap.add_argument("--title", required=True)
    args = ap.parse_args()

    try:
        import tkinter as tk

        from PIL import Image, ImageTk
    except ImportError as exc:
        print(f"[inky-emulator] display server unavailable: {exc}", file=sys.stderr)
        sys.exit(1)

    sw = args.width * args.scale
    sh = args.height * args.scale
    mono = "Menlo" if platform.system() == "Darwin" else "Courier"
    frame_queue: queue.Queue[tuple[bytes, tuple[int, int, int], str]] = queue.Queue(
        maxsize=4
    )

    def reader() -> None:
        stdin = sys.stdin.buffer
        while True:
            header = stdin.read(4)
            if len(header) < 4:
                break
            (size,) = struct.unpack(">I", header)
            data = stdin.read(size)
            if len(data) < size:
                break
            payload = pickle.loads(data)
            while not frame_queue.empty():
                try:
                    frame_queue.get_nowait()
                except queue.Empty:
                    break
            try:
                frame_queue.put_nowait(payload)
            except queue.Full:
                pass

    threading.Thread(target=reader, daemon=True).start()

    root = tk.Tk()
    root.title(f"Inky Emulator — {args.title}")
    root.resizable(False, False)
    root.configure(bg="#1a1a2e")

    canvas = tk.Canvas(
        root,
        width=sw + _BORDER_PX * 2,
        height=sh + _BORDER_PX * 2,
        bg="#1a1a2e",
        bd=0,
        highlightthickness=0,
    )
    canvas.pack(padx=10, pady=(10, 2))

    status_var = tk.StringVar(value="Waiting for first image…")
    tk.Label(
        root,
        textvariable=status_var,
        font=(mono, 10),
        fg="#6a6a8a",
        bg="#1a1a2e",
    ).pack(pady=(0, 8))

    photo_ref: list[object] = [None]

    def poll() -> None:
        try:
            img_bytes, border_rgb, status_text = frame_queue.get_nowait()
            pil_img = Image.open(io.BytesIO(img_bytes))
            scaled = pil_img.resize((sw, sh), Image.Resampling.NEAREST)
            photo_ref[0] = ImageTk.PhotoImage(scaled)
            r, g, b = border_rgb
            canvas.delete("all")
            canvas.create_rectangle(
                0,
                0,
                sw + _BORDER_PX * 2,
                sh + _BORDER_PX * 2,
                fill=f"#{r:02x}{g:02x}{b:02x}",
                outline="",
            )
            canvas.create_image(
                _BORDER_PX,
                _BORDER_PX,
                anchor=tk.NW,
                image=photo_ref[0],
            )
            status_var.set(status_text)
        except queue.Empty:
            pass
        root.after(30, poll)

    poll()
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
