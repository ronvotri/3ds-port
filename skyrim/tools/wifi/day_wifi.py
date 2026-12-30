"""Day du lieu Skyrim sang 3DS qua Wi-Fi (3DS dang mo ftpd), chi gui tep da doi.

Dung: python day_wifi.py                 (hoi dia chi 3DS lan dau, nho lai)
      python day_wifi.py --chi-ghi-so    (chi ghi so tep vao thu muc SD, khong can 3DS)
"""
import ftplib
import hashlib
import io
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1] / "dist"
SO = "wifi.manifest"
XA = "/3ds/OpenSK"


def so_tep(folder, nho):
    """{ten: sha256} cua moi tep trong folder; nho ket qua theo kich thuoc va gio sua."""
    cache = json.loads(nho.read_text(encoding="utf8")) if nho.is_file() else {}
    moi, ket = {}, {}
    for p in sorted(folder.iterdir()):
        if not p.is_file() or p.name == SO:
            continue
        st = p.stat()
        dau = [st.st_size, st.st_mtime_ns]
        if cache.get(p.name, [None])[0] == dau:
            h = cache[p.name][1]
        else:
            d = hashlib.sha256()
            with p.open("rb") as f:
                while khoi := f.read(1 << 20):
                    d.update(khoi)
            h = d.hexdigest()
        moi[p.name] = [dau, h]
        ket[p.name] = h
    nho.write_text(json.dumps(moi), encoding="utf8")
    return ket


def doc_so(ftp, duong):
    buf = io.BytesIO()
    try:
        ftp.retrbinary("RETR " + duong, buf.write)
        return json.loads(buf.getvalue().decode("utf8"))
    except (ftplib.error_perm, ValueError):
        return {}


def gui(ftp, nguon, dich):
    """Gui vao tep tam roi doi ten, de mat mang khong lam hong ban cu."""
    with nguon.open("rb") as f:
        ftp.storbinary("STOR " + dich + ".tam", f, blocksize=64 * 1024)
    try:
        ftp.delete(dich)
    except ftplib.error_perm:
        pass
    ftp.rename(dich + ".tam", dich)


def tao_thu_muc(ftp, duong):
    di = ""
    for phan in duong.strip("/").split("/"):
        di += "/" + phan
        try:
            ftp.mkd(di)
        except ftplib.error_perm:
            pass


def dong_bo(ftp, sd, cia, so_cuc_bo, bao=print):
    """Gui cac tep khac so tren the. Tra ve danh sach ten da gui."""
    tao_thu_muc(ftp, XA)
    tren_may = doc_so(ftp, f"{XA}/{SO}")
    da_gui = []
    can = [n for n, h in so_cuc_bo.items() if tren_may.get(n) != h]

    def ghi_so():
        ftp.storbinary(f"STOR {XA}/{SO}", io.BytesIO(json.dumps(tren_may).encode("utf8")))

    for i, ten in enumerate(can, 1):
        nguon = sd / ten
        bao(f"[{i}/{len(can)}] {ten}  ({nguon.stat().st_size / 1e6:.1f} MB)")
        tren_may.pop(ten, None)
        ghi_so()
        t = time.time()
        gui(ftp, nguon, f"{XA}/{ten}")
        tren_may[ten] = so_cuc_bo[ten]
        ghi_so()
        da_gui.append(ten)
        bao(f"      xong sau {time.time() - t:.0f} giay")
    if cia.is_file():
        h = hashlib.sha256(cia.read_bytes()).hexdigest()
        if tren_may.get("cia:" + cia.name) != h:
            tao_thu_muc(ftp, "/cias")
            bao(f"Gui {cia.name} vao /cias")
            gui(ftp, cia, "/cias/" + cia.name)
            tren_may["cia:" + cia.name] = h
            ghi_so()
            da_gui.append(cia.name)
    return da_gui


def main():
    sd = DIST / "SD/3ds/OpenSK"
    if not sd.is_dir():
        sys.exit(f"Khong thay thu muc {sd}")
    print("Dang xem cac tep tren PC...")
    so = so_tep(sd, HERE / "nho-sha256.json")
    (sd / SO).write_text(json.dumps(so), encoding="utf8")
    if "--chi-ghi-so" in sys.argv:
        print("Da ghi so:", len(so), "tep")
        return
    luu = HERE / "dia-chi.txt"
    cu = luu.read_text().strip() if luu.is_file() else ""
    hoi = f"Dia chi 3DS hien tren man hinh ftpd{f' [{cu}]' if cu else ''}: "
    dia = input(hoi).strip() or cu
    host, _, port = dia.partition(":")
    if not host:
        sys.exit("Chua co dia chi.")
    ftp = ftplib.FTP()
    ftp.connect(host, int(port or 5000), timeout=60)
    ftp.login()
    luu.write_text(dia)
    gui_roi = dong_bo(ftp, sd, DIST / "OpenSK-Skyrim-New3DS.cia", so)
    ftp.quit()
    print("Xong." if gui_roi else "Tren may da moi nhat.", f"Da gui {len(gui_roi)} tep.")
    if any(n.endswith(".cia") for n in gui_roi):
        print("Co CIA moi trong /cias: cai bang FBI.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError, ftplib.Error) as e:
        sys.exit(f"Loi: {e}\nKiem tra 3DS dang mo ftpd va cung mang Wi-Fi. Chay lai se gui tiep phan con thieu.")
