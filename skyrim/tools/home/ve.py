"""Icon 48x48 va banner 256x128 tu goc_icon.png, goc_banner.webp (hinh nguoi dung chon;
logo Skyrim la nhan hieu cua Bethesda). <python co PIL> ve.py <thu_muc>"""
import sys, wave
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter

ra = Path(sys.argv[1])
ic = Image.new("RGBA", (512, 512), (16, 18, 24, 255))
ic.alpha_composite(Image.open(ra / "goc_icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS))
ic.resize((48, 48), Image.LANCZOS).save(ra / "icon.png")

g = Image.open(ra / "goc_banner.webp").convert("RGBA")
trang = Image.new("RGBA", g.size, (255, 255, 255, 255))
trang.alpha_composite(g)
rgb = trang.convert("RGB")
hop = ImageChops.difference(rgb, Image.new("RGB", g.size, (255, 255, 255))).convert("L").point(lambda v: v > 12 and 255).getbbox()
logo = rgb.crop(hop)
logo.thumbnail((244, 116), Image.LANCZOS)
# tach nen trang: cang toi cang dam; them vien sang de khong chim tren nen HOME toi
a = logo.convert("L").point(lambda v: min(255, int((245 - v) * 1.5)) if v < 245 else 0)
hinh = logo.convert("RGBA")
hinh.putalpha(a)
o = ((256 - logo.width) // 2, (128 - logo.height) // 2)
mat = Image.new("L", (256, 128), 0)
mat.paste(a, o)
vien = mat.point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
ban = Image.new("RGBA", (256, 128), (236, 240, 248, 0))
ban.putalpha(vien)
ban.alpha_composite(hinh, o)
ban.save(ra / "banner.png")
with wave.open(str(ra / "im.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(32000); w.writeframes(bytes(4 * 16000))
