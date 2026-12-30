"""Ve lai font189 (chu cua giao dien moi) co them chu Viet, bang DejaVu Sans thu hep.

Dung: <python co matplotlib> va_font189.py <cay_ma>   (giu nguyen mang mist189)
"""
import re
import sys
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

path = Path(sys.argv[1]) / "engine/app/ctr/font189.inc"
old = path.read_text(encoding="ascii")
mist = old[old.index("static const unsigned char mist189[]"):]
ttf = str(Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf")
VI = "\u01a0\u01a1\u01af\u01b0" + "".join(map(chr, range(0x1EA0, 0x1EFA)))
NARROW = 0.86


def char(i):
    if i >= 480:
        return VI[i - 480]
    c = bytes([i]).decode("cp1251", "replace") if i < 256 else chr(i - 256 + 160)
    return " " if i < 32 or i == 127 or c in "\ufffd\u00ad\u0098" else c


def array(name, data):
    rows = (",".join(map(str, data[i:i + 32])) for i in range(0, len(data), 32))
    return "static const unsigned char %s[]={\n%s\n};\n" % (name, "".join("    " + r + ",\n" for r in rows).rstrip("\n"))


out = "// DejaVu Sans (Bitstream Vera derivative licence), narrowed; CP1251 + U+00A0..017F + Vietnamese.\n"
for cell, size, base in ((18, 14, 14), (24, 19, 19)):
    font = ImageFont.truetype(ttf, size * 4)
    adv, bits = [], []
    for i in range(480 + len(VI)):
        c = char(i)
        width = font.getlength(c)
        pad = 8 * 4  # room above and below for stacked accents
        big = Image.new("L", (int(max(cell * 4, width * 1.3)), cell * 4 + 2 * pad))
        ImageDraw.Draw(big).text((4, base * 4 + pad), c, font=font, anchor="ls", fill=255)
        big = big.resize((max(1, round(big.width * NARROW)), big.height), Image.Resampling.LANCZOS)
        big = big.crop((0, 0, cell * 4, big.height))
        box = big.getbbox()
        top, bottom = pad, pad + cell * 4
        if box:
            top, bottom = min(top, box[1]), max(bottom, box[3])
        glyph = big.crop((0, top, cell * 4, bottom)).resize((cell, cell), Image.Resampling.LANCZOS)
        px = glyph.tobytes()
        adv.append(max(2, min(cell, round(width * NARROW / 4))))
        bits.extend((px[j] & 240) | (px[j + 1] >> 4) for j in range(0, len(px), 2))
    out += array("advance189_%d" % cell, adv) + array("alpha189_%d" % cell, bits)
path.write_text(out + mist, encoding="ascii", newline="\n")
print("font189:", 480 + len(VI), "chu")
