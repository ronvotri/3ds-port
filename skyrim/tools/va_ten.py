"""Ten, icon, banner "Skyrim 3DS" (home/icon.png, home/banner.bnr do home/ve.py + bannertool tao):
python3 -I va_ten.py <cay_ma>"""
import shutil
import sys
from pathlib import Path

ctr = Path(sys.argv[1]) / "engine/app/ctr"
home = Path(__file__).with_name("home")
for n in ("icon.png", "banner.bnr"):
    shutil.copyfile(home / n, ctr / "home96" / n)
p = ctr / "build.sh"
s = p.read_text(encoding="utf-8")
old = '"OpenSK: Skyrim" "An open-source engine for The Elder Scrolls V: Skyrim on New Nintendo 3DS" "OpenSK Project"'
new = '"Skyrim 3DS" "Skyrim 3DS Viet hoa - New Nintendo 3DS" "OpenSK Project"'
if old in s:
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")
elif new not in s:
    sys.exit("build.sh: khong thay ten cu")
print("da doi ten")
