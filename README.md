# Ragnarok 3DS

**Việt hóa bởi Votri Valley**

Mốc Việt hóa **1.0 chính thức** dùng **VV09** trên port **0.137**. Các bản cập nhật sau lấy VV09 làm gốc. Bản từng phát hành với tên 1.0 trên port 0.136 được gọi là **VV07 cũ**.

## Cài bản một biểu tượng

1. Sao lưu `3ds/ro3ds`. Nếu đã có VV09, chỉ cần chép thư mục `cia` từ gói **MOT-ICON-CHO-VV09** vào gốc thẻ. Nếu cài mới hoặc đang dùng VV07/VV08, chép cả `3ds` và `cia` từ bộ FULL VV09 rồi chép đè `cia` từ gói một biểu tượng.
2. Mở FBI, cài **Ragnarok-3DS.cia** trước rồi **RO3DS-VotriValley.cia**. Kể cả khi đã có hai biểu tượng cũ, hãy cài đè cả hai file, không gỡ game. Khởi động lại máy.
3. Mở **Ragnarok 3DS** trên HOME. Khi có Wi-Fi, game tự kiểm tra bản mới. Nhấn **A** để cập nhật hoặc **B** để bỏ qua. Giữ **B** khi mở để chơi ngay.

Cắm sạc khi cập nhật. Tránh nút cập nhật gốc trong game vì có thể mất bản dịch. Mở bằng Homebrew Launcher sẽ bỏ qua bước kiểm tra.

Đã thử cài đè, kiểm tra qua mạng và mở game khi kết nối lỗi trên Azahar. Chưa xác nhận hiển thị HOME trên máy thật. Kiểm tra nhân vật trước khi lưu. Nếu thiếu nhân vật, thoát game và giữ bản sao lưu.

### Thay đổi ở VV09

- Bổ sung bản dịch cho thú nuôi, nấu ăn, nhiệm vụ, trang bị và hội thoại. Một số câu dịch máy chưa được rà tay.
- Giữ các sửa lỗi kính lúp, thao tác trang bị và điều chỉnh âm lượng.
- Port 0.137 thay 24 trong 32 gói dữ liệu và tắt NPC đồng hành.

## Kênh cập nhật

Trình khởi động đọc [danh sách tệp có chữ ký](ragnarok/stable.txt). Hiện kênh ghi nhận bản CIA 10 của VV09 và chưa có gói mới hơn. [Thông tin đối chiếu](ragnarok/latest.json) có mã SHA-256 cho bộ cài đè một biểu tượng. Việc sửa JSON riêng lẻ không kích hoạt cập nhật.
