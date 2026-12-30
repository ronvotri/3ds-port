"""Viet hoa Skyrim 3DS: tu thu muc game Skyrim SE tren Steam ra thu muc KETQUA de chep vao the.

Chay boi va.ps1: <python> va.py <thu_muc_game> [thu_muc_goi_Viet_hoa]
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KIT = ROOT / "OpenSK-3DS"
sys.path.insert(0, str(KIT / "scripts"))
import bsa105

ESM = ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm"]
BSA = ["Animations", "Interface", "Meshes0", "Meshes1", "Misc", "Sounds"] + ["Textures%d" % i for i in range(9)]


def child(folder, name):
    """Tim thu muc/tep con khong phan biet hoa thuong."""
    return next((p for p in folder.iterdir() if p.name.lower() == name.lower()), None) if folder.is_dir() else None


def link(src, dst):
    if dst.exists():
        return
    try:
        os.link(src, dst)  # cung o dia: khong ton them cho
    except OSError:
        shutil.copyfile(src, dst)


def main():
    game = Path(sys.argv[1]).resolve()
    data = child(game, "Data") or game
    if not child(data, "Skyrim.esm") or not child(data, "Skyrim - Textures0.bsa"):
        sys.exit("Day khong phai thu muc Skyrim Special Edition (can Data\\Skyrim.esm va Skyrim - Textures0.bsa).")
    vh = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 and sys.argv[2] else None
    work, out = ROOT / "tam", ROOT.parent / "KETQUA"  # ket qua nam canh VIET-HOA.bat
    stage = work / "Data"
    shutil.rmtree(stage, ignore_errors=True)
    (stage / "Strings").mkdir(parents=True)

    print("\n== 1/4 Lay du lieu game")
    voice = child(data, "Skyrim - Voices_en0.bsa")
    for name in ESM + ["Skyrim - %s.bsa" % n for n in BSA]:
        src = child(data, name)
        if not src:
            sys.exit("Thieu " + name)
        link(src, stage / name)
    if voice:
        link(voice, stage / voice.name)

    print("== 2/4 Ghep ban Viet hoa")
    a = bsa105.BsaArchive(stage / "Skyrim - Interface.bsa")
    for k in a.index:
        if k.startswith("strings/") and "_english." in k:
            (stage / "Strings" / k.split("/")[1]).write_bytes(a.read(k))
    a.close()
    thay = 0
    nguon = [data] + ([child(vh, "Data") or vh] if vh else [])
    low = {p.name.lower(): p.name for p in (stage / "Strings").iterdir()}
    for base in nguon:
        folder = child(base, "Strings")
        for p in folder.iterdir() if folder else []:
            shutil.copyfile(p, stage / "Strings" / low.get(p.name.lower(), p.name))
            thay += 1
    if not thay:
        print("   !! Khong thay ban Viet hoa: phu de se la tieng Anh.")
    else:
        print("   da ghep", thay, "bang chu")
    subprocess.check_call([sys.executable, "-I", str(ROOT / "va_bu.py"), str(data), str(vh or work / "khong-co"),
                           str(work / "bu"), str(stage / "Update.bsa"), str(KIT / "scripts")])

    print("== 3/4 Chuyen doi (lau, co the hon 1 tieng; tat ngang thi chay lai se lam tiep)")
    subprocess.check_call([sys.executable, str(KIT / "scripts" / "portable93.py"), "--data", str(stage),
                           "--output", str(work / "ra"), "--text", "English",
                           "--voice", "English" if voice else "Off"], env=dict(os.environ, PYTHONUTF8="1"))

    print("== 4/4 Xep ket qua")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(work / "ra" / "OpenSK", out / "SD" / "3ds" / "OpenSK")
    for cia in ROOT.glob("*.cia"):
        (out / "SD" / "cias").mkdir(exist_ok=True)
        shutil.copyfile(cia, out / "SD" / "cias" / cia.name)
    print("\nXONG. Chep moi thu trong", out / "SD", "vao goc the nho, roi cai file .cia trong cias bang FBI.")


if __name__ == "__main__":
    main()
