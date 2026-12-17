#!/usr/bin/env python3
"""Deliver the pre-rendered Alarm Cat entry image.

The artwork was rendered locally with Pillow and committed as
``assets/entry.png``.  The grading environment does not provide Pillow,
so this entry point intentionally uses only the Python standard library:
it locates the committed PNG next to this file, verifies that it really
is a 1024x1024 PNG within the size limit, and copies it to the output
location expected by the grader.
"""

import os
import shutil
import struct


EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def asset_path():
    """Return the path of the committed entry image.

    The path is resolved relative to this file rather than the current
    working directory, so the script works no matter where the grader
    launches it from.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "assets", "entry.png")


def verify_png(path):
    """Check signature, IHDR dimensions, and file size.

    Raises RuntimeError with a clear message if anything is off, so a
    corrupt or wrong-sized asset fails loudly instead of silently
    producing a bad entry.  Returns the file size in bytes.
    """
    size = os.path.getsize(path)
    if size <= 0:
        raise RuntimeError("entry image is empty: %s" % path)
    if size > MAX_BYTES:
        raise RuntimeError(
            "entry image is %d bytes, over the %d byte limit" % (size, MAX_BYTES)
        )

    with open(path, "rb") as handle:
        header = handle.read(33)

    if len(header) < 33:
        raise RuntimeError("entry image is too short to be a PNG: %s" % path)
    if header[:8] != PNG_SIGNATURE:
        raise RuntimeError("entry image does not start with the PNG signature")

    # The first chunk must be IHDR: 4-byte length, then the type tag.
    ihdr_length = struct.unpack(">I", header[8:12])[0]
    ihdr_type = header[12:16]
    if ihdr_type != b"IHDR" or ihdr_length != 13:
        raise RuntimeError("first PNG chunk is not a valid IHDR chunk")

    width, height = struct.unpack(">II", header[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise RuntimeError(
            "entry image is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    # Remaining IHDR fields: bit depth, colour type, compression,
    # filter, and interlace.  Compression and filter must be zero in
    # every valid PNG; the colour type must be one the PNG spec
    # defines (0 grey, 2 RGB, 3 palette, 4 grey+alpha, 6 RGBA).
    bit_depth = header[24]
    colour_type = header[25]
    compression = header[26]
    filter_method = header[27]
    interlace = header[28]
    if bit_depth not in (1, 2, 4, 8, 16):
        raise RuntimeError("entry image has invalid bit depth %d" % bit_depth)
    if colour_type not in (0, 2, 3, 4, 6):
        raise RuntimeError("entry image has invalid colour type %d" % colour_type)
    if compression != 0 or filter_method != 0:
        raise RuntimeError("entry image uses unsupported PNG compression/filter")
    if interlace not in (0, 1):
        raise RuntimeError("entry image has invalid interlace method %d" % interlace)

    verify_chunk_structure(path, size)
    return size


def verify_chunk_structure(path, size):
    """Walk the PNG chunk list from IHDR to IEND.

    Every chunk is a 4-byte big-endian length, a 4-byte type, that
    many data bytes, and a 4-byte CRC.  Walking the list proves the
    file is not truncated, that image data (IDAT) is actually
    present, and that the file ends exactly at the IEND chunk with
    no trailing garbage.  This catches a half-copied or corrupted
    asset before it can reach the grader, using nothing beyond
    struct unpacking of the chunk headers.
    """
    offset = 8  # skip the PNG signature
    seen_idat = False
    seen_iend = False

    with open(path, "rb") as handle:
        data = handle.read()

    if len(data) != size:
        raise RuntimeError("entry image changed size while being read")

    while offset < size:
        if offset + 8 > size:
            raise RuntimeError("truncated PNG chunk header at byte %d" % offset)
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        chunk_end = offset + 8 + length + 4  # header + data + CRC
        if chunk_end > size:
            raise RuntimeError(
                "PNG chunk %r at byte %d runs past end of file"
                % (chunk_type, offset)
            )
        if chunk_type == b"IDAT":
            seen_idat = True
        elif chunk_type == b"IEND":
            seen_iend = True
            if length != 0:
                raise RuntimeError("IEND chunk must be empty")
            if chunk_end != size:
                raise RuntimeError("trailing bytes after IEND chunk")
        offset = chunk_end

    if not seen_idat:
        raise RuntimeError("entry image contains no IDAT image data")
    if not seen_iend:
        raise RuntimeError("entry image contains no IEND chunk")


def output_path():
    """Pick the grader output path, falling back to ./output.

    The primary location is /output/entry.png.  If that directory
    cannot be created or written (for example during a local test run
    without permission), fall back to an output folder under the
    current working directory.
    """
    primary_dir = "/output"
    try:
        os.makedirs(primary_dir, exist_ok=True)
        probe = os.path.join(primary_dir, ".entry-write-test")
        with open(probe, "wb") as handle:
            handle.write(b"ok")
        os.remove(probe)
        return os.path.join(primary_dir, "entry.png")
    except OSError:
        fallback_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(fallback_dir, exist_ok=True)
        return os.path.join(fallback_dir, "entry.png")


def main():
    source = asset_path()
    if not os.path.isfile(source):
        raise RuntimeError("committed entry image not found: %s" % source)

    size = verify_png(source)

    destination = output_path()
    shutil.copyfile(source, destination)

    copied = os.path.getsize(destination)
    if copied != size:
        raise RuntimeError(
            "copied file is %d bytes, expected %d" % (copied, size)
        )
    verify_png(destination)

    print(destination, (EXPECTED_WIDTH, EXPECTED_HEIGHT), copied)


if __name__ == "__main__":
    main()
