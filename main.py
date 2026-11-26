"""Copy the validated entry.png (a 1024x1024 PNG, at most 1 MiB) to the output directory."""

import os
import struct
import shutil

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def read_png_dimensions(path):
    """Return (width, height) from the IHDR chunk of a PNG file, or raise ValueError."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path}: not a valid PNG file (bad signature or truncated header)")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path}: not a valid PNG file (first chunk is not IHDR)")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def _same_bytes(first, second):
    """Return True when the two files have identical length and contents, compared in chunks."""
    if os.path.getsize(first) != os.path.getsize(second):
        return False
    with open(first, "rb") as a, open(second, "rb") as b:
        while True:
            chunk_a = a.read(65536)
            chunk_b = b.read(65536)
            if chunk_a != chunk_b:
                return False
            if not chunk_a:
                return True


out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
dst = os.path.join(out, "entry.png")

if not os.path.isfile(src):
    raise FileNotFoundError(f"entry.png is missing; expected it at {src}")

size = os.path.getsize(src)
if size > MAX_BYTES:
    raise ValueError(f"{src}: PNG is {size} bytes, exceeds the {MAX_BYTES}-byte limit")
width, height = read_png_dimensions(src)
if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
    raise ValueError(
        f"{src}: PNG is {width}x{height}, expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
    )

shutil.copyfile(src, dst)
if not _same_bytes(src, dst):
    raise IOError(f"copy verification failed: {dst} does not match {src} byte-for-byte")
