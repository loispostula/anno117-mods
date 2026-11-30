"""FileDB (Anno 117 binary tree, trailer magic 0xFFFFFFFD) reader and writer, stdlib only.

Layout as read from the game files (every rule is checked by a byte-identical round trip, see tests):
  node stream   tag record (int32 extra, int32 id<0x8000), attribute record (int32 size, int32 id>=0x8000)
                followed by the value padded with zeros to 8 bytes, close record (int32 extra, int32 0).
                A close at depth 0 ends the stream.
  tag names     int32 count, count x uint16 id, count x NUL-terminated name, zero padding to 8 bytes
  attr names    same, then 4 zero bytes
  trailer       int32 node count (tags + attributes + 1), int32 tag table offset, int32 attr table offset,
                int32 8, int32 -3

A Node is (id, children, value): value is bytes for attributes, None for tags. `extra` ints are kept.
"""
import struct

MAGIC = -3


class Node:
    __slots__ = ("id", "kids", "value", "extra", "close_extra")

    def __init__(self, id, kids=None, value=None, extra=0, close_extra=0):
        self.id, self.kids, self.value, self.extra, self.close_extra = id, kids if kids is not None else [], value, extra, close_extra

    def is_attr(self):
        return self.value is not None


class Doc:
    def __init__(self, root, tags, attrs, tail_gap=b"", count=None):
        self.root, self.tags, self.attrs, self.tail_gap, self.count = root, tags, attrs, tail_gap, count

    def name(self, node):
        return (self.attrs if node.id & 0x8000 else self.tags).get(node.id, hex(node.id))

    def find(self, node, name):
        return [k for k in node.kids if self.name(k) == name]

    def first(self, node, *path):
        for p in path:
            f = self.find(node, p)
            if not f:
                return None
            node = f[0]
        return node


def _names(data, off):
    n = struct.unpack_from("<i", data, off)[0]
    off += 4
    ids = struct.unpack_from(f"<{n}H", data, off)
    off += 2 * n
    out = {}
    for i in ids:
        end = data.index(b"\0", off)
        out[i] = data[off:end].decode("utf-8")
        off = end + 1
    return out, off


def is_filedb(data):
    if len(data) < 36:
        return False
    cnt, t, a, eight, magic = struct.unpack_from("<iiiii", data, len(data) - 20)
    return magic == MAGIC and eight == 8 and 0 <= t <= a < len(data)


def parse(data):
    cnt, tag_off, attr_off, eight, magic = struct.unpack_from("<iiiii", data, len(data) - 20)
    if magic != MAGIC:
        raise ValueError("not a FileDB file")
    tags, _ = _names(data, tag_off)
    attrs, _ = _names(data, attr_off)
    root = Node(0)
    stack = [root]
    off = 0
    while True:
        a, i = struct.unpack_from("<ii", data, off)
        off += 8
        if i == 0:
            if len(stack) == 1:
                root.close_extra = a
                break
            stack.pop().close_extra = a
            continue
        if i & 0x8000:
            stack[-1].kids.append(Node(i, value=data[off:off + a]))
            off += (a + 7) // 8 * 8
        else:
            node = Node(i, extra=a)
            stack[-1].kids.append(node)
            stack.append(node)
    return Doc(root, tags, attrs, data[off:tag_off], cnt)


def _table(names):
    ids = list(names)
    out = struct.pack("<i", len(ids)) + struct.pack(f"<{len(ids)}H", *ids)
    return out + b"".join(names[i].encode("utf-8") + b"\0" for i in ids)


def count_nodes(node, _top=True):
    return sum(1 + (0 if k.is_attr() else count_nodes(k, False)) for k in node.kids) + (1 if _top else 0)


def write(doc, keep_count=True):
    out = bytearray()

    def emit(node):
        for k in node.kids:
            if k.is_attr():
                out.extend(struct.pack("<ii", len(k.value), k.id))
                out.extend(k.value)
                out.extend(b"\0" * ((-len(k.value)) % 8))
            else:
                out.extend(struct.pack("<ii", k.extra, k.id))
                emit(k)
                out.extend(struct.pack("<ii", k.close_extra, 0))

    emit(doc.root)
    out.extend(struct.pack("<ii", doc.root.close_extra, 0))
    out.extend(doc.tail_gap)
    tag_off = len(out)
    out.extend(_table(doc.tags))
    out.extend(b"\0" * ((-len(out)) % 8))
    attr_off = len(out)
    out.extend(_table(doc.attrs))
    out.extend(b"\0" * ((-len(out)) % 8 + 4))
    cnt = doc.count if keep_count and doc.count is not None else count_nodes(doc.root)
    out.extend(struct.pack("<iiiii", cnt, tag_off, attr_off, 8, MAGIC))
    return bytes(out)


def ints(node):
    """Attribute value as int32 list; a value shorter than 4 bytes is one little-endian int ([] if empty)."""
    v = node.value
    if len(v) < 4:
        return [int.from_bytes(v, "little", signed=True)] if v else []
    return list(struct.unpack(f"<{len(v) // 4}i", v[:len(v) // 4 * 4]))


def set_int(node, value, index=0):
    b = bytearray(node.value)
    struct.pack_into("<i", b, 4 * index, value)
    node.value = bytes(b)
