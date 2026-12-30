# Viet hoa phan ma: chu co dau cho man duoi, nhan menu tieng Viet (thay cot English).
#   python3 -I va_viet.py <cay_ma>
import re
import sys
from pathlib import Path

T = Path(sys.argv[1])
HERE = Path(__file__).resolve().parent


def edit(path, old, new):
    p = T / path
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    if s.count(old) != 1:
        sys.exit(f"{path}: khong thay dung 1 cho: {old[:60]!r} ({s.count(old)})")
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


edit("engine/app/ctr/glyph93.h", "    if (c>=0xa0 && c<=0x17f) return 256+c-0xa0;\n",
     """    if (c>=0xa0 && c<=0x17f) return 256+c-0xa0;
    if (c==0x1a0 || c==0x1a1) return 480+c-0x1a0; /* Vietnamese */
    if (c==0x1af || c==0x1b0) return 482+c-0x1af;
    if (c>=0x1ea0 && c<=0x1ef9) return 484+c-0x1ea0;
""")
edit("engine/app/ctr/hud95_app.h", "extern const u8 g_font_adv[480];", "extern const u8 g_font_adv[574];")
g = "tools/gen_font.py"
edit(g, "COLS, ROWS = 16, 30\nCOUNT = COLS*ROWS\n",
     "COLS, ROWS = 16, 36\nCOUNT = 574\nVI = '\\u01a0\\u01a1\\u01af\\u01b0' + ''.join(map(chr, range(0x1ea0, 0x1efa)))\n")
edit(g, "        ch = bytes([b]).decode('cp1251') if b<256 else chr(b-256+0xa0)",
     "        ch = bytes([b]).decode('cp1251') if b<256 else chr(b-256+0xa0) if b<480 else VI[b-480]")
edit(g, "        d.text((ox, oy), ch, font=font, fill=255)\n", """        if b < 480:
            d.text((ox, oy), ch, font=font, fill=255)
        else:  # stacked accents are taller than the cell: squeeze only those glyphs
            tall = Image.new('L', (CW, CH+16), 0)
            ImageDraw.Draw(tall).text((ox, oy+8), ch, font=font, fill=255)
            box = tall.getbbox()
            top, bottom = min(box[1], 8), max(box[3], 8+CH)
            part = tall.crop((0, top, CW, bottom))
            im.paste(part if part.height == CH else part.resize((CW, CH), Image.Resampling.LANCZOS))
""")

VI = dict(
    novice="Tập sự", apprentice="Học việc", adept="Thành thạo", expert="Chuyên gia", master="Bậc thầy", legend="Huyền thoại",
    resume="Chơi tiếp", new_game="Chơi mới", settings="Cài đặt", controls="Điều khiển", quit="Thoát", wide="Màn hình rộng",
    invert="Đảo trục Y", difficulty="Độ khó", volume="Âm lượng chung", music="Nhạc", effects="Hiệu ứng", voices="Giọng nói",
    look_speed="Tốc độ C-Stick", fps="Hiện FPS", subtitles="Phụ đề chung", stick="Pad", cstick="C Stick", up="Lên", down="Xuống",
    left="Trái", right="Phải", move="Di chuyển", look="Nhìn", activate="Tương tác", sprint="Chạy / lùi", jump="Nhảy",
    weapon="Vũ khí", left_hand="Tay trái", right_hand="Tay phải", journal="Nhật ký", shout="Tiếng hét", favorites="Yêu thích",
    sneak="Lén đi", camera="Góc nhìn", pause="Tạm dừng", wait="Chờ", options="CÀI ĐẶT", on="BẬT", off="TẮT",
    reset="X - Đặt lại", back="B - Quay lại", change="A - Đổi", paused="TẠM DỪNG  /  NEW 3DS", pad="ĐIỀU KHIỂN  /  NEW 3DS",
    exit_game="X - Thoát game", hold="Giữ B để chạy nhanh", unpause="B - Chơi tiếp", load="TẢI GAME", save="LƯU GAME",
    quick="<   Lưu nhanh   >", auto="<   Tự lưu %d   >", slot="<   Ô %d   >", corrupt="Bị hỏng", empty_slot="Trống",
    level_save="Cấp %u    Lần lưu %lu", sd="Không đọc được thẻ SD", busy="Đang đọc / ghi...",
    load_confirm="Tải? Phần chưa lưu sẽ mất", overwrite="Ghi đè bản lưu này?", no_save="Không có bản lưu",
    a_load="A   Tải", a_save="A   Lưu", confirm="A   Có       B   Hủy", save_load="L / R   Lưu / tải",
    quick_hint="Trong game: L / R + START   Lưu nhanh", select_settings="SELECT   Cài đặt",
    pause_hint="Y   Điều khiển    X   Thoát    B   Chơi", quit_confirm="THOÁT GAME?", progress="Phần chưa lưu",
    lost="sẽ bị mất", a_quit="A - Thoát", b_cancel="B - Hủy", loading="Đang tải", skills="KỸ NĂNG", magic="PHÉP THUẬT",
    items="VẬT PHẨM", map="BẢN ĐỒ", quests="NHẬT KÝ", leave="B  Thoát", skip="A  Bỏ qua", reply="A  Trả lời",
    level="CẤP  %lu", skyrim="Skyrim", home="ZL  Nhật ký      START  Dừng", empty="Trống",
    navigate="D-pad  Chọn      B  Quay lại", zoom="L / R  Thu phóng      B  Quay lại", xp="KN   %.1f / %.1f",
    cost="%s   Tốn %.0f", equipped="Đang dùng", weight="Nặng %.1f     Tổng %.1f", equip="A  Trang bị / dùng      B  Quay lại",
    hands="L / R  Chọn tay      B  Quay lại", pad_back="B  Quay lại", pad_select="A  Chọn", close="ZL  Đóng",
    center="X  Về nhân vật", fav="X  Yêu thích", tamriel="Tamriel", drag="Vuốt để kéo bản đồ", magicka="Phép lực",
    health="Máu", stamina="Thể lực", gold="Nặng  %s      Vàng  %s", hand="L / R   Chọn tay", north="B", message="Thông báo",
    scroll_choice="Lên / xuống: chữ   Trái / phải: chọn", scroll="Lên / xuống   Cuộn", choice="Trái / phải   Chọn",
    no_rest="Không mở được menu nghỉ.", sleep="Ngủ", hours="%02d:%02d     Đã chọn: %.0f giờ", no_items="Danh sách trống",
    shortcut="Trong game: SELECT + trái / phải", minus="Trái   -1 giờ", plus="Phải   +1 giờ", minus4="L   -4 giờ",
    l_hand="L   Tay trái", plus4="R   +4 giờ", r_hand="R   Tay phải", slot1="Trái   Ô 1", slot2="Phải   Ô 2",
    sleeping="Đang ngủ...", waiting="Đang chờ...", stop="B  Dừng", start="A  Bắt đầu", select="A  Chọn", menu="Menu",
    barter="Mua bán", training="Huấn luyện", container="Đồ vật", book="Sách", lock="Phá khóa", craft="Chế tạo",
    dpad="D-pad   Chọn", accept="A   Xác nhận", pick="Circle Pad   Xoay que", turn="C Stick   Vặn khóa",
    pages="L / R   Lật trang", transfer="A   Chuyển", side="Trái / phải   Đổi bên", buy="A   Mua / bán", make="A   Chế tạo",
    train="A   Học", combat="Không dùng được khi đang đánh.", no_fav="Chưa mở được mục yêu thích.",
    name_hint="Tên nhân vật", keyboard="Không mở được bàn phím", name_length="Tên tối đa 31 byte", race="Chủng tộc",
    sex="Giới", name="Tên", female="Nữ", male="Nam", create="TẠO NHÂN VẬT", character="NHÂN VẬT", done="Xong",
    adjust="Trái / phải   Đổi", enter="A   Nhập tên", apply="A   Áp dụng", new_hint="X   Tên       START   Xong",
    edit_hint="X   Tên     START   Xong     B   Quay lại", applying="Đang áp dụng...", prisoner="Tù nhân",
    loading_level="ĐANG TẢI     Cấp %u", rotate="C Stick   Xoay mô hình", no_quick="Không có bản lưu nhanh",
    yes="Có", no="Không", close_journal="Đóng nhật ký?", quantity="Số lượng", step="Trái / phải   Từng cái",
    big_step="L / R   Bước lớn", cancel="B   Hủy", ok="A   Đồng ý",
    newer_save="Bản lưu này cần OpenSK mới hơn.", bad_save="Bản lưu bị hỏng.", save_error="Lưu hoặc tải bị lỗi.",
    quick_load="Đang tải nhanh...", cant_save="Lúc này chưa lưu được.")

VI["continue"] = "A   Tiếp tục"
# Nhan cua giao dien moi (ban goc 30/12)
VI.update(all188="Tất cả", weapons188="Vũ khí", apparel188="Trang phục", potions188="Thuốc", scrolls188="Cuộn phép",
    food188="Đồ ăn", ingredients188="Nguyên liệu", books188="Sách", keys188="Chìa khóa", misc188="Linh tinh",
    shouts188="Tiếng hét", powers188="Năng lực", active188="Hiệu ứng", damage188="Sát thương", armor188="Giáp",
    weight188="Nặng", price188="Giá", drop188="Y Vứt", charge188="Nạp", unlock188="Y Mở khóa", wear188="A  Mặc",
    remove188="A  Tháo", use188="A  Dùng", read188="A  Đọc", cost188="Tốn", novice188="Tập sự",
    apprentice188="Học việc", adept188="Thành thạo", expert188="Chuyên gia", master188="Bậc thầy",
    free188="Tùy ý", daily188="Mỗi ngày 1 lần")
p = T / "engine/app/ctr/labels93.inc"
row = re.compile(r'^(ROW93\((\w+),\s*"(?:[^"\\]|\\.)*",\s*)"((?:[^"\\]|\\.)*)"', re.M)
seen = []


def swap(m):
    new = VI.get(m[2])
    if new is None:
        return m[0]
    if m[3] != new and re.findall(r"%[-0-9.]*l?[a-z]", m[3]) != re.findall(r"%[-0-9.]*l?[a-z]", new):
        sys.exit(f"{m[2]}: sai ma dinh dang")
    seen.append(m[2])
    return f'{m[1]}"{new}"'


s = row.sub(swap, p.read_text(encoding="utf-8"))
p.write_text(s, encoding="utf-8", newline="\n")
rows = len(re.findall(r"^ROW93\(", s, re.M))
print("nhan menu:", len(seen), "/", rows, "| chua dich:", [m[2] for m in row.finditer(s) if m[2] not in VI])
# Chu o man tieu de duoc ve san luc chuyen doi (ca ban da dong goi converter)
old = '"English": ("CONTINUE","NEW GAME","SETTINGS","CONTROLS","QUIT","LOADING"),'
new = '"English": ("TIẾP TỤC","CHƠI MỚI","CÀI ĐẶT","ĐIỀU KHIỂN","THOÁT","ĐANG TẢI"),'
for f in ("engine/app/ctr/title93.py", "build/unix125/scripts/title93.py"):
    if (T / f).is_file():
        edit(f, old, new)
