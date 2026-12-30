"""Nguoi mat toc, mat chan: kho anh GPU chi 4-5 MB. Cho noi toi 14 MB khi bo nho linear con du.
python3 -I va_anh.py <cay_ma>"""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / "engine/app/ctr/land_gpu.h"
s = p.read_text(encoding="utf-8")
if "va_con_cho" in s:
    sys.exit(0)


def doi(old, new):
    global s
    if s.count(old) != 1:
        sys.exit(f"land_gpu.h: khong thay dung 1 cho: {old[:60]!r} ({s.count(old)})")
    s = s.replace(old, new)


doi("static unsigned map_budget110(void) { return (adaptive110?4u:5u)<<20; }\n",
    "static unsigned map_budget110(void) { return (adaptive110?4u:5u)<<20; }\n"
    "/* them cho khi may con du: luon chua lai 12 MB cho phan khac */\n"
    "static int va_con_cho(unsigned dang, unsigned them) {\n"
    "    return dang+them<=(14u<<20) && linearSpaceFree()>them+(12u<<20);\n"
    "}\n")
doi("    while (resident_bytes+size>map_budget110())\n",
    "    while (resident_bytes+size>map_budget110() && !va_con_cho(resident_bytes,size))\n")
doi("    evictions++;\n",
    "    evictions++;\n"
    '    if (evictions%500==1) OSK_LOGI("va: kho anh %u KiB, linear trong %u KiB, da bo %u",\n'
    "        resident_bytes>>10,(unsigned)(linearSpaceFree()>>10),evictions);\n")
p.write_text(s, encoding="utf-8", newline="\n")
print("da noi kho anh")
