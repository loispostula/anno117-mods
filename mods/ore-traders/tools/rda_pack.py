"""Minimal RDA v2.2 writer (the container of .a7m islands), stdlib only.

Layout written, as found in vanilla islands (see tests): 18-byte magic "Resource File V2.2", 766 zero bytes,
uint64 offset of the first block header, then for each file: zlib data, zlib-compressed 560-byte directory
entry (UTF-16LE name padded to 520 bytes, uint64 offset, compressed size, size, timestamp 0, 0), and a 32-byte
block header (uint32 flags=1 compressed, uint32 count=1, uint64 compressed directory size, uint64 560,
uint64 offset of the next block header or the file size for the last one).
"""
import struct
import sys
import zlib

MAGIC = b"Resource File V2.2"
LEVEL = 1  # vanilla data starts with 78 01


def pack(files, level=LEVEL):
    """files: list of (name, bytes). Returns the archive bytes."""
    out = bytearray(MAGIC + b"\0" * 766 + b"\0" * 8)
    first = None
    prev_hdr = None
    for name, data in files:
        comp = zlib.compress(data, level)
        off = len(out)
        out.extend(comp)
        entry = name.encode("utf-16-le").ljust(520, b"\0") + struct.pack("<5Q", off, len(comp), len(data), 0, 0)
        cdir = zlib.compress(entry, level)
        out.extend(cdir)
        hdr = len(out)
        out.extend(struct.pack("<IIQQQ", 1, 1, len(cdir), len(entry), 0))
        if first is None:
            first = hdr
        if prev_hdr is not None:
            struct.pack_into("<Q", out, prev_hdr + 24, hdr)
        prev_hdr = hdr
    struct.pack_into("<Q", out, 784, first)
    struct.pack_into("<Q", out, prev_hdr + 24, len(out))
    return bytes(out)


def unpack(data):
    """Returns [(name, bytes)] in archive order (compressed, uncompressed, no memory-resident blocks)."""
    out = []
    nxt = struct.unpack_from("<Q", data, 784)[0]
    while nxt < len(data):
        flags, count, dsize, dunc, nn = struct.unpack_from("<IIQQQ", data, nxt)
        d = data[nxt - dsize:nxt]
        if flags & 2 or flags & 4:
            raise ValueError("encrypted or memory-resident block not supported")
        if flags & 1:
            d = zlib.decompress(d)
        for i in range(count):
            e = d[i * 560:(i + 1) * 560]
            name = e[:520].decode("utf-16-le").split("\0")[0]
            o, c, s, ts, _ = struct.unpack("<5Q", e[520:560])
            raw = data[o:o + c]
            out.append((name, zlib.decompress(raw) if c != s or flags & 1 else raw))
        nxt = nn
    return out


if __name__ == "__main__":
    # rda_pack.py out.rda name=path ...
    files = []
    for a in sys.argv[2:]:
        n, p = a.split("=", 1)
        files.append((n, open(p, "rb").read()))
    open(sys.argv[1], "wb").write(pack(files))
