"""Icon 48x48 va banner 256x128 tu goc_icon.png, goc_banner.webp (hinh nguoi dung chon;
logo Skyrim la nhan hieu cua Bethesda). <python co PIL> ve.py <thu_muc>"""
import sys, wave
from pathlib import Path
from PIL import Image, ImageChops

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
b = Image.new("RGB", (256, 128), (255, 255, 255))
b.paste(logo, ((256 - logo.width) // 2, (128 - logo.height) // 2))
b.convert("RGBA").save(ra / "banner.png")
with wave.open(str(ra / "im.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(32000); w.writeframes(bytes(4 * 16000))
