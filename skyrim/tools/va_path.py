"""Sua duong dan anh kieu SE de bo chuyen doi tim thay file trong BSA.

SE ghi mot so duong dan thanh "...\\build\\pc\\data\\textures\\x.dds" hoac "|textures\\x.dds".
Dung: python3 -I va_path.py <cay_ma_nguon>   (chay lai nhieu lan khong sao)
"""
import sys
from pathlib import Path

FIX = """    // SE: "|textures/..." and ".../build/pc/data/textures/..." leaked from the build machines
    while (!{v}.empty() && ({v}[0] == '|' || {v}[0] == ' ')) {v}.erase(0, 1);
    for (const char *mark : {{"|", "data/textures/"}}) {{
        const size_t at = {v}.rfind(mark);
        if (at != std::string::npos) {v}.erase(0, at + (mark[0] == '|' ? 1 : 5));
    }}
"""


def edit(path, before, var):
    text = path.read_text(encoding="utf8")
    if "leaked from the build machines" in text:
        return
    if text.count(before) != 1:
        raise SystemExit(f"{path}: khong tim thay cho sua")
    path.write_text(text.replace(before, FIX.format(v=var) + before), encoding="utf8")
    print("da sua", path)


root = Path(sys.argv[1])
for base in (root, root / "build/unix125/src"):
    oskc = base / "tools/oskc"
    if not oskc.is_dir():
        continue
    edit(oskc / "util.cpp", '    if (!starts_with(s, "textures/")) s = "textures/" + s;\n    return s;\n', "s")
    edit(oskc / "esm_reader.cpp", '    if (o.empty()) return o;\n    std::string r = root;', "o")
