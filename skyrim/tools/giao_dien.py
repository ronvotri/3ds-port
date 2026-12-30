# Dong goi Data/interface cua bo Viet hoa thanh Update.bsa (v104, khong nen) de de len giao dien goc.
#   python3 -I giao_dien.py <thu_muc_goi_VH> <Update.bsa>
import struct
import sys
from pathlib import Path


def tes_hash(name, is_file):
    name = name.lower().replace("/", "\\")
    root, ext = name, ""
    if is_file and "." in name:
        i = name.rindex(".")
        root, ext = name[:i], name[i:]
    b = root.encode("cp1252")
    n = len(b)
    h1 = (b[-1] if n else 0) | ((b[-2] if n > 2 else 0) << 8) | (n << 16) | ((b[0] if n else 0) << 24)
    h1 |= {".kf": 0x80, ".nif": 0x8000, ".dds": 0x8080, ".wav": 0x80000000}.get(ext, 0)

    def roll(data):
        h = 0
        for c in data:
            h = (h * 0x1003F + c) & 0xFFFFFFFF
        return h

    h2 = (roll(b[1:-2]) + roll(ext.encode())) & 0xFFFFFFFF
    return (h2 << 32) | h1


src = Path(sys.argv[1]) / "Data"
folders = {}
for p in src.rglob("*"):
    if p.is_file():
        folders.setdefault(str(p.parent.relative_to(src)).replace("/", "\\").lower(), []).append(p)
order = sorted(folders, key=lambda f: tes_hash(f, False))
files = {f: sorted(folders[f], key=lambda p: tes_hash(p.name, True)) for f in order}
nfiles = sum(map(len, files.values()))
folder_names = sum(len(f) + 1 for f in order)
names = b"".join(p.name.lower().encode("cp1252") + b"\0" for f in order for p in files[f])
block = 36 + 16 * len(order)
data_at = block + folder_names + len(order) + 16 * nfiles + len(names)
head = struct.pack("<4s8I", b"BSA\0", 104, 36, 3, len(order), nfiles, folder_names, len(names), 0)
records, blocks, blobs, at, off = b"", b"", [], block, data_at
for f in order:
    records += struct.pack("<QII", tes_hash(f, False), len(files[f]), at + len(names))
    b = bytes([len(f) + 1]) + f.encode("cp1252") + b"\0"
    for p in files[f]:
        data = p.read_bytes()
        b += struct.pack("<QII", tes_hash(p.name, True), len(data), off)
        off += len(data)
        blobs.append(data)
    blocks += b
    at += len(b)
Path(sys.argv[2]).write_bytes(head + records + blocks + names + b"".join(blobs))
print("giao dien:", nfiles, "tep,", off, "byte")
# Cac cong cu giao dien uu tien tep roi trong Data/Interface hon tep trong goi
for f in (f for f in order if f.startswith("interface")):
    d = Path(sys.argv[2]).parent / "Interface" / f.replace("\\", "/")[len("interface"):].lstrip("/")
    d.mkdir(parents=True, exist_ok=True)
    for p in files[f]:
        (d / p.name.lower()).write_bytes(p.read_bytes())
print("da chep tep roi vao Data/Interface")
