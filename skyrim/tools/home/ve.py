"""Ve icon 48x48 va banner 256x128 "Skyrim 3DS": <python co PIL + matplotlib> ve.py <icon_goc.png> <thu_muc_ra>"""
import sys, wave
from pathlib import Path
import matplotlib
from PIL import Image, ImageDraw, ImageFont

goc, ra = Path(sys.argv[1]), Path(sys.argv[2])
f = Path(matplotlib.get_data_path()) / "fonts/ttf"
def font(n): return ImageFont.truetype(str(f / "DejaVuSerif-Bold.ttf"), n)

def chu(d, x, y, t, fo, mau, vien, w=1):
    d.text((x, y), t, font=fo, fill=mau, anchor="mm", stroke_width=w, stroke_fill=vien)

# dau rong lay tu icon cua port goc (CC BY 4.0, ghi credit trong CREDITS.txt)
rong = Image.open(goc).convert("RGBA")
ic = Image.new("RGBA", (48 * 4, 48 * 4), (12, 16, 26, 255))
ic.alpha_composite(rong.resize((128, 128), Image.LANCZOS), (32, 0))
d = ImageDraw.Draw(ic)
chu(d, 96, 138, "SKYRIM", font(32), (235, 240, 248, 255), (0, 0, 0, 255), 4)
chu(d, 96, 171, "3DS", font(36), (232, 190, 96, 255), (0, 0, 0, 255), 4)
ic.resize((48, 48), Image.LANCZOS).save(ra / "icon.png")

S = 4
b = Image.new("RGBA", (256 * S, 128 * S), (0, 0, 0, 0))
d = ImageDraw.Draw(b)
chu(d, 128 * S, 46 * S, "SKYRIM", font(40 * S), (232, 238, 248, 255), (20, 26, 40, 255), 3 * S)
for x0, x1 in ((24, 82), (174, 232)):
    d.line((x0 * S, 88 * S, x1 * S, 88 * S), fill=(170, 184, 205, 255), width=2 * S)
chu(d, 128 * S, 90 * S, "3DS", font(30 * S), (232, 190, 96, 255), (40, 24, 4, 255), 3 * S)
b.resize((256, 128), Image.LANCZOS).save(ra / "banner.png")
with wave.open(str(ra / "im.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(32000); w.writeframes(bytes(4 * 16000))
