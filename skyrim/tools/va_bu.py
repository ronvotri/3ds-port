"""Bu file ma game co nhac den nhung khong co trong ban Steam, bang file gan giong nhat.

Dung: python3 -I va_bu.py <Data_game> <thu_muc_goi_VH> <thu_muc_tam> <Update.bsa> <thu_muc_scripts_converter>
Gop file the vao cung Update.bsa voi giao dien Viet hoa.
"""
import shutil
import subprocess
import sys
from pathlib import Path

game, vh, tmp, update, scripts = map(Path, sys.argv[1:6])
sys.path.insert(0, str(scripts))
import bsa105

T, M = "textures/", "meshes/"
THAY = {
    T + "actors/alduin/alduineyes_n.dds": T + "actors/alduin/alduin_n.dds",
    T + "architecture/windhelm/anotherwall1_nrmfdh.dds": T + "architecture/windhelm/anotherwall1_n.dds",
    T + "architecture/windhelm/arena3b_n.dds": T + "architecture/windhelm/wharenabplane_n.dds",
    T + "architecture/windhelm/wharenawallstains.dds": T + "architecture/windhelm/whbrickdecal1.dds",
    T + "architecture/windhelm/whicedecal01.dds": T + "architecture/windhelm/whbrickdecal1.dds",
    T + "architecture/windhelm/whicedecal01_n.dds": T + "architecture/windhelm/whbrickdecal1_n.dds",
    T + "armor/thievesguild/m/thievesguildarmorcapm_nv2.dds": T + "armor/thievesguild/m/thievesguildarmorcapmv2_n.dds",
    T + "effects/fxfireanim04.dds": T + "effects/fxfireanim04loop.dds",
    T + "landscape/grass/blackreachgrassobj01.dds": T + "landscape/grass/reachgrassobj01.dds",
    T + "landscape/grass/volcanicashgrass02_n.dds": T + "dlc02/landscape/grass/volcanicashgrass02_n.dds",
    T + "landscape/snow03_n.dds": T + "landscape/snow02_n.dds",
    M + "clutter/stockade/stockadebarricade01.nif": M + "clutter/stockade/stockadebarricade/stockadebarricade01.nif",
    M + "effects/fxdragonfireexplosion.nif": M + "effects/fxalduinexplosion.nif",
    M + "actors/icewraith/fxicewraithexplosion01.nif": M + "magic/magicespikevolleyexplosion.nif",
    M + "actors/icewraith/fxicewraithexplosion02.nif": M + "magic/magicespikevolleyexplosion.nif",
    M + "magic/magspiderspitexplosion.nif": M + "magic/magspiderspitmouthfx.nif",
    M + "magic/fxfirepillar01.nif": M + "magic/firewallfx01.nif",
}

archives = []
for p in sorted(game.glob("*.bsa")):
    if "Voices" not in p.name and "Sounds" not in p.name:
        archives.append(bsa105.BsaArchive(p))
src = tmp / "src"
shutil.rmtree(tmp, ignore_errors=True)
(src / "Data").mkdir(parents=True)
# giao dien Viet hoa: tu goi rieng, hoac da cai san trong Data cua game
for base in (vh / "Data", vh, game):
    giao = next((p for p in base.glob("*") if p.is_dir() and p.name.lower() == "interface"), None)
    if giao:
        shutil.copytree(giao, src / "Data" / "interface")
        break
done = 0
for new, old in THAY.items():
    for a in archives:
        if old in a.index:
            out = src / "Data" / new
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(a.read(old))
            done += 1
            break
    else:
        print("khong thay file the:", old)
print("bu:", done, "/", len(THAY))
subprocess.check_call([sys.executable, "-I", str(Path(__file__).with_name("giao_dien.py")), str(src), str(update)])
