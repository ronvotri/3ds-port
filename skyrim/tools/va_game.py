"""Gan va_update.c vao game (chay sau cac va khac): python3 -I va_game.py <cay_ma>"""
import shutil
import sys
from pathlib import Path

T = Path(sys.argv[1])
CTR = T / "engine/app/ctr"


def edit(path, old, new):
    s = path.read_text(encoding="utf-8-sig" if path.suffix == ".rsf" else "utf-8")
    if new in s:
        return
    if s.count(old) != 1:
        sys.exit(f"{path.name}: khong thay dung 1 cho: {old[:50]!r} ({s.count(old)})")
    path.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


shutil.copyfile(Path(__file__).with_name("va_update.c"), CTR / "va_update.c")
main = CTR / "main.c"
edit(main, "int main(void) {\n    gfxInitDefault();\n    consoleInit(GFX_BOTTOM,NULL);\n",
     "int va_update(void);\nint main(void) {\n    gfxInitDefault();\n    consoleInit(GFX_BOTTOM,NULL);\n"
     "    if (va_update()) { gfxExit(); return 0; }\n")
b = CTR / "build.sh"
edit(b, "engine/app/ctr/main.c engine/platform/ctr/*.c",
     "engine/app/ctr/main.c engine/app/ctr/va_update.c engine/platform/ctr/*.c")
edit(b, '-I"$DEVKITPRO/libctru/include" ', '-I"$DEVKITPRO/libctru/include" -I"$DEVKITPRO/portlibs/3ds/include" ')
edit(b, "-lcitro3d -lctru", '-L"$DEVKITPRO/portlibs/3ds/lib" -lcurl -lmbedtls -lmbedx509 -lmbedcrypto -lz -lcitro3d -lctru')
edit(b, 'cp engine/app/ctr/font189.txt "$out/cia_romfs/font189.txt"\n',
     'cp engine/app/ctr/font189.txt "$out/cia_romfs/font189.txt"\ncp /etc/ssl/certs/ca-certificates.crt "$out/cia_romfs/cacert.pem"\n')
# so ban nam trong TitleVersion de may cho cai de ban moi len ban cu
edit(b, "-mtp=soft -mword-relocations -D__3DS__", "-mtp=soft -mword-relocations -DVA_BAN=${VA_BAN:-1} -D__3DS__")
edit(b, "-ver 1072 \\", "-ver $((1072 + ${VA_BAN:-1})) \\")
edit(b, "grep -Eq 'TitleVersion: +1\\.3\\.0 \\(1072\\)' ctrtool.log", 'grep -Eq "TitleVersion: .*\\($((1072 + ${VA_BAN:-1}))\\)" ctrtool.log')
edit(CTR / "ctr.rsf", "   - am:app\n", "   - am:app\n   - am:net\n")
print("da gan tu cap nhat")
