# Va cac script Python cua converter cho ban SE - duoc va_se.py goi
import shutil
from pathlib import Path


def apply(edit, tree):
    here = Path(__file__).resolve().parent
    shutil.copyfile(here / "bsa105.py", Path(tree) / "engine/app/ctr/bsa105.py")
    edit("tools/ctr-converter/package93.py", '"magic88.py","panels88.py","radar88.py"',
         '"magic88.py","panels88.py","radar88.py","bsa105.py"')
    m = "engine/app/ctr/magic88.py"
    edit(m, "class Archive:", """import bsa105


class Archive:
    def __init__(self,path):
        self.bsa=bsa105.BsaArchive(path)
        self.index={key(p):(p,0,0) for p in self.bsa.index if p.isascii()}
    def image(self,k):
        path=self.index[k][0]
        try: return Image.open(io.BytesIO(self.bsa.read(path))).convert('RGBA')
        except Exception as e: raise RuntimeError(path) from e


class OldArchive:""")
    t = "engine/app/ctr/title_dragon93.py"
    edit(t, "def find_ci(directory: Path, name: str) -> Optional[Path]:",
         """from bsa105 import BsaArchive, parts  # noqa: E402,F811


def find_ci(directory: Path, name: str) -> Optional[Path]:
    if not (directory / name).is_file() and parts(directory / name):
        return directory / name""")
    p = "tools/ctr-converter/portable93.py"
    edit(p, "        if not (data/n).is_file():", "        if not ((data/n).is_file() or (data/n.replace('.bsa','0.bsa')).is_file()):")


def apply_title(edit):
    t = "engine/app/ctr/title_dragon93.py"
    edit(t, '''if self.type(i) == "NiTriShape"]''', '''if self.type(i) in ("NiTriShape", "BSTriShape")]''')
    edit(t, """        data_b = r.i32()
        skin_b = r.i32()
        nmat = r.u32()
        r.take(8 * nmat)
        r.i32()  # active material
        r.u8()   # needs update
        shader_b = r.i32()
        alpha_b = r.i32()
        if data_b < 0 or self.type(data_b) != "NiTriShapeData":
            raise ValueError(f"{self.label}: unsupported geometry data block")
""", """        bs = self.type(b) == "BSTriShape"
        data_b, packed = -1, None
        if bs:
            r.take(16)  # bound
            r.i32()     # skin
            shader_b = r.i32()
            alpha_b = r.i32()
            desc = int.from_bytes(bytes(r.take(8)), "little")
            ntri, nvert = r.u16(), r.u16()
            r.u32()     # data size
            packed = self.read_bs(r, desc, ntri, nvert)
        else:
            data_b = r.i32()
            r.i32()     # skin
            nmat = r.u32()
            r.take(8 * nmat)
            r.i32()  # active material
            r.u8()   # needs update
            shader_b = r.i32()
            alpha_b = r.i32()
        if not bs and (data_b < 0 or self.type(data_b) != "NiTriShapeData"):
            raise ValueError(f"{self.label}: unsupported geometry data block")
""")
    edit(t, "        gd = self.read_tri_shape_data(data_b)", "        gd = packed if bs else self.read_tri_shape_data(data_b)")
    edit(t, "    def read_logo(self)", '''    def read_bs(self, r, desc, ntri, nv):
        """Special Edition packed vertices; NIF "Tangents"/"Bitangents" as in read_tri_shape_data."""
        flags, stride = (desc >> 44) & 0xfff, (desc & 15) * 4
        fields = []
        if flags & 1:
            fields += [("pos", "<f4", 3), ("bx", "<f4")]
        if flags & 2:
            fields += [("uv", "<f2", 2)]
        if flags & 8:
            fields += [("nrm", "u1", 3), ("by", "u1")]
            if flags & 16:
                fields += [("tan", "u1", 3), ("bz", "u1")]
        if flags & 32:
            fields += [("col", "u1", 4)]
        used = np.dtype(fields).itemsize
        if not (flags & 1) or not (flags & 2) or used > stride:
            raise ValueError(f"{self.label}: unknown vertex layout")
        v = np.frombuffer(bytes(r.take(nv * stride)), np.dtype(fields + [("rest", "u1", stride - used)]), nv)
        def unit(x):
            return x.astype(np.float64) / 255.0 * 2.0 - 1.0
        nrm = unit(v["nrm"]) if flags & 8 else None
        tan_raw = unit(v["tan"]) if flags & 16 else None
        bitan_raw = np.stack([v["bx"].astype(np.float64), unit(v["by"]), unit(v["bz"])], 1) if flags & 16 else None
        col = v["col"].astype(np.float64) / 255.0 if flags & 32 else None
        tris = np.frombuffer(bytes(r.take(ntri * 6)), "<u2").reshape(ntri, 3)
        return dict(nv=nv, pos=v["pos"].astype(np.float64), nrm=nrm, tan_raw=tan_raw, bitan_raw=bitan_raw,
                    col=col, uv=v["uv"].astype(np.float64), tris=tris, vflags=flags)

    def read_logo(self)''')
