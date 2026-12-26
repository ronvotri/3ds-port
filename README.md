# Ragnarok 3DS

**Việt hóa bởi Votri Valley**

Mốc Việt hóa **1.0 chính thức** dùng **VV09** trên port **0.137**. Các bản cập nhật sau lấy VV09 làm gốc. Bản từng phát hành với tên 1.0 trên port 0.136 được gọi là **VV07 cũ**.

## Dành cho người chơi

**Cập nhật tự động trên 3DS chưa hoạt động.** Nút cập nhật trong game VV09 vẫn trỏ tới nguồn của tác giả và có thể ghi đè bản dịch. Hãy sao lưu `3ds/ro3ds` trước khi cập nhật thủ công.

### Giữ nhân vật khi chuyển bản

- **Đã có VV09** — Để đổi tên và banner trên HOME thành **Ragnarok 3DS**, dùng FBI cài đè CIA mới. Không cần chép lại dữ liệu game. Nếu dùng Homebrew Launcher, chép đè `3ds/ro3ds/ro3ds.3dsx` từ gói mới.
- **Đang dùng VV07 hoặc VV08** — Tắt máy, sao lưu toàn bộ `3ds/ro3ds` sang PC. Gộp hai thư mục `3ds` và `cia` của bộ 1.0 VV09 vào gốc thẻ. Cài đè `RO3DS-VotriValley.cia` bằng FBI. Giữ thư mục game cũ trên thẻ.
- Mở game từ HOME và kiểm tra nhân vật trước khi lưu. Nếu thiếu nhân vật, thoát game và giữ bản sao lưu.

### Thay đổi ở VV09

- Bổ sung bản dịch cho thú nuôi, nấu ăn, nhiệm vụ, trang bị và hội thoại. Một số câu dịch máy chưa được rà tay.
- Giữ các sửa lỗi kính lúp, thao tác trang bị và điều chỉnh âm lượng.
- Port 0.137 thay 24 trong 32 gói dữ liệu và tắt NPC đồng hành.

## Kênh cập nhật

[Tệp thông tin phiên bản](ragnarok/latest.json) · [Đường dẫn JSON cho ứng dụng](https://raw.githubusercontent.com/ronvotri/3ds-port/main/ragnarok/latest.json)

Khi kiểm tra phiên bản, dùng `build` và `revision` để phân biệt hai bản cùng tên 1.0. Trường `latest` mô tả bản Việt hóa hiện có. Khi `enabled` là `false` hoặc `packages` trống, ứng dụng phải bỏ qua bước tải và cho phép chơi ngoại tuyến. Hai mã SHA-256 trong `latest` dùng để đối chiếu CIA và 3DSX của VV09.

Kho này chỉ lưu thông tin phiên bản. Chưa có gói cài tự động.
