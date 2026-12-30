"""Icon 48x48 va banner 256x128 tu goc_icon.png, goc_banner.png (hinh nguoi dung chon;
logo Skyrim la nhan hieu cua Bethesda). <python co PIL> ve.py <thu_muc>"""
import sys, wave
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter

ra = Path(sys.argv[1])
ic = Image.new("RGBA", (512, 512), (16, 18, 24, 255))
ic.alpha_composite(Image.open(ra / "goc_icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS))
ic.resize((48, 48), Image.LANCZOS).save(ra / "icon.png")

# hinh nguoi dung gui da tach nen san: giu nguyen do trong, chi cat sat va thu nho
g = Image.open(ra / "goc_banner.png").convert("RGBA")
assert g.getextrema()[3][0] == 0, "hinh khong co nen trong"
logo = g.crop(g.getchannel("A").point(lambda v: v > 8 and 255).getbbox())
logo.thumbnail((248, 120), Image.LANCZOS)
ban = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
ban.paste(logo, ((256 - logo.width) // 2, (128 - logo.height) // 2))
ban.save(ra / "banner.png")
with wave.open(str(ra / "im.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(32000); w.writeframes(bytes(4 * 16000))
