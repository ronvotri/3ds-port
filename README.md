# Ragnarok 3DS

**Việt hóa bởi Votri Valley**

Mốc Việt hóa **1.0 chính thức** dùng **VV09** trên port **0.137**. Các bản cập nhật sau lấy VV09 làm gốc. Bản từng phát hành với tên 1.0 trên port 0.136 được gọi là **VV07 cũ**.

## Dành cho người chơi

1. Sao lưu thư mục `3ds/ro3ds`. Nếu đã cài game VV09 bằng CIA, dùng FBI cài thêm **Ragnarok-Update.cia**. Nếu cài mới, chép `3ds` và `cia` vào gốc thẻ rồi cài cả hai CIA.
2. Mở **Ragnarok 3DS Update** (biểu tượng mũi tên) trên HOME để kiểm tra phiên bản trước khi chơi.
3. Khi có bản mới, nhấn **A** để tải và cài hoặc **B** để bỏ qua. Cắm sạc và giữ thẻ trong máy khi cài.

Biểu tượng game cũ mở thẳng trò chơi. Tránh nút cập nhật gốc trong game vì có thể mất bản dịch. Trình cập nhật hỗ trợ bản CIA và giữ các gói dữ liệu cũ trên thẻ. Chưa thử trên 3DS thật.

### Giữ nhân vật khi chuyển bản

- **Đã có VV09** — Để đổi tên và banner trên HOME thành **Ragnarok 3DS**, dùng FBI cài đè CIA mới. Không cần chép lại dữ liệu game. Nếu dùng Homebrew Launcher, chép đè `3ds/ro3ds/ro3ds.3dsx` từ gói mới.
- **Đang dùng VV07 hoặc VV08** — Tắt máy, sao lưu toàn bộ `3ds/ro3ds` sang PC. Gộp hai thư mục `3ds` và `cia` của bộ 1.0 VV09 vào gốc thẻ. Cài đè `RO3DS-VotriValley.cia` bằng FBI. Giữ thư mục game cũ trên thẻ.
- Mở game từ HOME và kiểm tra nhân vật trước khi lưu. Nếu thiếu nhân vật, thoát game và giữ bản sao lưu.

### Thay đổi ở VV09

- Bổ sung bản dịch cho thú nuôi, nấu ăn, nhiệm vụ, trang bị và hội thoại. Một số câu dịch máy chưa được rà tay.
- Giữ các sửa lỗi kính lúp, thao tác trang bị và điều chỉnh âm lượng.
- Port 0.137 thay 24 trong 32 gói dữ liệu và tắt NPC đồng hành.

## Kênh cập nhật

Trình khởi động đọc [danh sách tệp có chữ ký](ragnarok/stable.txt). Hiện kênh ghi nhận bản CIA 10 của VV09 và chưa có gói mới hơn. [Thông tin đối chiếu](ragnarok/latest.json) có mã SHA-256 cho bộ full và bộ cài thêm. Việc sửa JSON riêng lẻ không kích hoạt cập nhật.
