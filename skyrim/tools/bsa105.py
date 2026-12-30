"""Doc goi BSA v104 (LE) va v105 (SE: LZ4, chia phan X0..X9.bsa)."""
import struct
import zlib
from pathlib import Path


def parts(path):
    path = Path(path)
    if path.is_file():
        return [path]
    found = [path.with_name(f"{path.stem}{i}{path.suffix}") for i in range(10)]
    return [p for p in found if p.is_file()]


def lz4_frame(src):
    """Giai nen mot khung LZ4 bang Python thuan (khi may khong co module lz4)."""
    if src[:4] != b"\x04\x22\x4d\x18":
        raise ValueError("Not an LZ4 frame")
    flg = src[4]
    i = 7 + (8 if flg & 8 else 0) + (4 if flg & 1 else 0)
    out = bytearray()
    while True:
        size = int.from_bytes(src[i:i + 4], "little")
        i += 4
        if not size:
            return bytes(out)
        raw, size = size & 0x80000000, size & 0x7FFFFFFF
        end = i + size
        if raw:
            out += src[i:end]
            i = end
        while i < end:
            token = src[i]
            i += 1
            n = token >> 4
            if n == 15:
                while True:
                    c = src[i]
                    i += 1
                    n += c
                    if c != 255:
                        break
            out += src[i:i + n]
            i += n
            if i >= end:
                break
            off = src[i] | src[i + 1] << 8
            i += 2
            n = token & 15
            if n == 15:
                while True:
                    c = src[i]
                    i += 1
                    n += c
                    if c != 255:
                        break
            n += 4
            start = len(out) - off
            if off >= n:
                out += out[start:start + n]
            else:
                out += (out[start:] * (n // off + 1))[:n]
        i = end + (4 if flg & 16 else 0)


class BsaArchive:
    def __init__(self, path):
        self.path = Path(path)
        self.index = {}
        self.files = []
        for p in parts(path):
            self._open(p)
        if not self.files:
            raise ValueError(f"{path}: not found")

    def _open(self, path):
        f = open(path, "rb")
        self.files.append(f)
        magic, version, start, flags, nd, nf, nfolder, nname, _ = struct.unpack("<4s8I", f.read(36))
        if magic != b"BSA\0" or version not in (104, 105) or (nf and flags & 3 != 3):
            raise ValueError(f"{path}: unsupported BSA")
        f.seek(start)
        size = 24 if version == 105 else 16
        counts = [struct.unpack_from("<I", f.read(size), 8)[0] for _ in range(nd)]
        entries = []
        for n in counts:
            folder = f.read(f.read(1)[0])[:-1]
            for _ in range(n):
                _, sz, off = struct.unpack("<QII", f.read(16))
                entries.append((folder, sz, off))
        names = f.read(nname).split(b"\0")
        for name, (folder, sz, off) in zip(names, entries):
            full = (folder + b"/" + name).decode("cp1252", "replace").lower().replace("\\", "/")
            self.index[full] = (f, version, flags, sz, off)

    def read(self, path):
        key = path.replace("\\", "/").lower().lstrip("/")
        f, version, flags, size, off = self.index[key]
        f.seek(off)
        raw = f.read(size & 0x3FFFFFFF)
        if flags & 0x100:
            raw = raw[1 + raw[0]:]
        if bool(flags & 4) == bool(size & 0x40000000):
            return raw
        if version == 105:
            try:
                import lz4.frame
                out = lz4.frame.decompress(raw[4:])
            except ImportError:
                out = lz4_frame(raw[4:])
        else:
            out = zlib.decompress(raw[4:])
        if len(out) != struct.unpack_from("<I", raw)[0]:
            raise ValueError(f"{self.path}: bad uncompressed size for {key}")
        return out

    def close(self):
        for f in self.files:
            f.close()
