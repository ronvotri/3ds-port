# Skyrim New 3DS Việt hóa

Bản thử. Mới chạy trên giả lập Azahar, **chưa thử trên máy thật**. Chỉ dành cho New 3DS / New 2DS XL.

- `OpenSK-Skyrim-New3DS.cia`: phần máy, menu tiếng Việt, tự cập nhật. **Không kèm dữ liệu game.**
- Mở game khi có Wi-Fi: tự kiểm tra bản mới, bấm A để cập nhật. Giữ B lúc mở để bỏ qua. Chỉ cập nhật file CIA, không đổi dữ liệu game.

**Tải bộ vá:** [Skyrim3DS-VietHoa-1.0.zip](Skyrim3DS-VietHoa-1.0.zip) (Windows). Giải nén, đọc `HUONG-DAN.txt`, kéo thư mục game Skyrim SE của bạn thả lên `VIET-HOA.bat`.
Mã nguồn của bộ vá nằm trong `tools/`.
Phụ đề tiếng Việt là bản dịch của nhóm khác, không kèm ở đây.

## Đẩy dữ liệu qua Wi-Fi
Mở ftpd trên 3DS, chạy `tools/wifi/DayQuaWifi.bat` trên PC, gõ địa chỉ ftpd hiện ra. Chỉ tệp đã đổi mới được gửi.
Script tìm dữ liệu ở `../../dist/SD/3ds/OpenSK` tính từ thư mục của nó.

## Tự sửa chữ
Ghi câu muốn đổi vào `viethoa/sua-chu.tsv`, mỗi dòng một câu, cách nhau bằng phím Tab:

    tên bảng chữ    mã chuỗi    câu tiếng Việt mới

Công cụ ghép file này vào game sẽ được thêm sau.

## Nguồn và ghi công
- Port: [OpenSK-New3DS](https://github.com/ponuno/OpenSK-New3DS) của ponuno (MIT), dựa trên OpenSK.
- Chữ trên màn: DejaVu Sans, Ubuntu Sans (giấy phép đi kèm trong CIA).
- Ghi công biểu tượng HOME nằm trong CIA (CREDITS.txt).

Không đăng file game hay bản dịch của người khác lên đây.

## Bản 1.0
- Sửa chữ tiếng Việt bị mất ở nhật ký và các menu.
- Sửa vật có hoạt ảnh không chạy khi dùng dữ liệu bản Steam.
- Sửa tường tháp Helgen không vỡ khi rồng tới.
- App tự cập nhật chỉ thay CIA. Muốn có chữ và hoạt ảnh đã sửa phải chạy lại bộ vá và chép lại dữ liệu.
- Đổi tên và hình ngoài màn HOME thành tên Skyrim 3DS.
- Logo Skyrim ở icon và banner là nhãn hiệu của Bethesda; dự án này là bản do người hâm mộ làm, không liên quan đến Bethesda.

## Bản 1.0.1

- Rớt mạng khi đang cập nhật thì tự nối lại và tải tiếp từ chỗ dở, mở game lần sau cũng tải tiếp.
- Tải chưa xong thì dừng lại chờ bấm nút, không tự vào game.

Bản đang cài phải tải lần này bằng cách cũ. Nếu kẹt, cài tay file `.cia` bằng FBI, save giữ nguyên.
