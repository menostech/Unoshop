import struct


def make_glb() -> bytes:
    return b"glTF" + struct.pack("<II", 2, 12)


def make_png() -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + b"\x00" * 20


def make_jpeg() -> bytes:
    return b"\xff\xd8\xff\xe0" + b"\x00" * 16


def make_webp() -> bytes:
    return b"RIFF" + struct.pack("<I", 20) + b"WEBP" + b"VP8 " + b"\x00" * 8