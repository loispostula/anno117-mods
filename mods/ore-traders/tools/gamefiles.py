"""Read files from an Anno 117 install: newest copy of each path across maindata/*.rda.

Archives are taken in file name order and a later archive overrides an earlier one, so the zz_patchfiles_*
archives win (assumption, same rule the other hub tools use). Stdlib only.
"""
import os
import re
from pathlib import Path

import rda


def maindata(game):
    """Accept the game folder or its maindata folder."""
    p = Path(game).expanduser()
    if (p / "maindata").is_dir():
        p = p / "maindata"
    if not any(p.glob("*.rda")):
        raise SystemExit(f"no .rda archives in {p}")
    return p


class Game:
    def __init__(self, game):
        self.dir = maindata(game)
        self.archives = sorted(self.dir.glob("*.rda"))
        self.newest = {}  # path -> (archive, offset, csize, size, flags, memres_block_offset)
        for arc in self.archives:
            with open(arc, "rb") as f:
                for name, o, c, s, ts, flags, mr in _entries(f):
                    self.newest[name] = arc

    def paths(self, pattern):
        rx = re.compile(pattern)
        return sorted(p for p in self.newest if rx.search(p))

    def read_many(self, paths):
        """Return {path: bytes} for the newest copy of each path."""
        want = {}
        for p in paths:
            want.setdefault(self.newest[p], set()).add(p)
        out = {}
        for arc, names in want.items():
            with open(arc, "rb") as f:
                for name, o, c, s, ts, flags, mr in rda.entries(f):
                    if name in names and name not in out:
                        out[name] = rda.read(f, o, c, s, flags, mr)
        missing = set(paths) - set(out)
        if missing:
            raise SystemExit(f"could not read {sorted(missing)[:3]}")
        return out

    def read(self, path):
        return self.read_many([path])[path]


def _entries(f):
    """Directory entries without reading memory-resident data blocks (faster than rda.entries)."""
    import struct
    import zlib
    f.seek(0)
    assert f.read(18) == b"Resource File V2.2"
    f.seek(18 + 766)
    nxt = struct.unpack("<Q", f.read(8))[0]
    size = os.fstat(f.fileno()).st_size
    while nxt < size:
        f.seek(nxt)
        flags, count, dsize, dunc, nn = struct.unpack("<IIQQQ", f.read(32))
        if not flags & 8:
            f.seek(nxt - dsize)
            d = f.read(dsize)
            if flags & 1:
                d = zlib.decompress(d)
            for i in range(count):
                e = d[i * 560:(i + 1) * 560]
                name = e[:520].decode("utf-16-le").split("\0")[0]
                o, c, s, ts, _ = struct.unpack("<QQQQQ", e[520:560])
                yield name, o, c, s, ts, flags, None
        nxt = nn
