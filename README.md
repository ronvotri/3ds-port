# Ragnarok Offline · Nintendo 3DS

**Việt hóa bởi Votri Valley**

Kênh thông tin cập nhật cho bản Việt hóa. Mốc gốc là **1.0 (VV07)** trên port 0.136. Bản mới nhất đã ghi nhận là **VV09** trên port 0.137.

## Dành cho người chơi

**Cập nhật tự động trên 3DS chưa hoạt động.** Nút cập nhật trong game VV09 vẫn trỏ tới nguồn của tác giả và có thể ghi đè bản dịch. Hãy sao lưu `3ds/ro3ds` trước khi cập nhật thủ công.

### Thay đổi ở VV09

- Bổ sung bản dịch cho thú nuôi, nấu ăn, nhiệm vụ, trang bị và hội thoại. Một số câu dịch máy chưa được rà tay.
- Giữ các sửa lỗi kính lúp, thao tác trang bị và điều chỉnh âm lượng.
- Port 0.137 thay 24 trong 32 gói dữ liệu và tắt NPC đồng hành.

## Kênh cập nhật

[Tệp thông tin phiên bản](ragnarok/latest.json) · [Đường dẫn JSON cho ứng dụng](https://raw.githubusercontent.com/ronvotri/3ds-port/main/ragnarok/latest.json)

Trường `latest` mô tả bản Việt hóa hiện có. Khi `enabled` là `false` hoặc `packages` trống, ứng dụng phải bỏ qua bước tải và cho phép chơi ngoại tuyến. Hai mã SHA-256 trong `latest` dùng để đối chiếu CIA và 3DSX của VV09.

Kho này chỉ lưu thông tin phiên bản. Chưa có gói cài tự động.
