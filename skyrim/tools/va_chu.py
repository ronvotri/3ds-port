"""Chu Viet trong menu SWF (nhat ky, sach...) va in hoa: python3 -I va_chu.py <cay_ma>"""
import sys
from pathlib import Path

T = Path(sys.argv[1])


def edit(rel, old, new):
    p = T / rel
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    if s.count(old) != 1:
        sys.exit(f"{rel}: khong thay dung 1 cho: {old[:60]!r} ({s.count(old)})")
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


# in hoa: o* u* va khoi chu co dau 1EA0..1EF9 (chan = hoa, le = thuong)
edit("shared/include/osk/utf8.h",
     "    return c >= 0x430u && c <= 0x44Fu ? c - 32u : c >= 0x450u && c <= 0x45Fu ? c - 80u : c;\n",
     "    if (c == 0x1A1u || c == 0x1B0u) return c - 1u;\n"
     "    if (c >= 0x1EA0u && c <= 0x1EF9u) return c & ~1u;\n"
     "    return c >= 0x430u && c <= 0x44Fu ? c - 32u : c >= 0x450u && c <= 0x45Fu ? c - 80u : c;\n")
# ban tieng Anh chi giu chu Latin: neu loi thoai la tieng Viet thi giu du bang chu Viet
edit("tools/oskc/main_hud.cpp",
     'if (lower(lang) == "english" && !thousands) letters.clear();',
     'if (lower(lang) == "english" && !thousands) {\n'
     '                const bool viet = std::any_of(letters.begin(), letters.end(), [](u32 c) { return c >= 0x1EA0 && c <= 0x1EF9; });\n'
     '                letters.clear();\n'
     '                if (viet) {\n'
     '                    for (u32 c : {0x102, 0x103, 0x110, 0x111, 0x128, 0x129, 0x168, 0x169, 0x1A0, 0x1A1, 0x1AF, 0x1B0}) letters.insert(c);\n'
     '                    for (u32 c = 0x1EA0; c <= 0x1EF9; c++) letters.insert(c);\n'
     '                }\n'
     '            }')
print("da va chu Viet")
