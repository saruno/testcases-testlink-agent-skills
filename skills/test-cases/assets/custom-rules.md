# Custom Test Case Rules — Project-Specific

> 📝 **Dành cho Tester**: File này dùng để định nghĩa các quy tắc viết test case
> riêng cho dự án của bạn. AI sẽ tự đọc file này khi tạo test case và tuân thủ
> tất cả quy tắc bạn liệt kê bên dưới.
>
> ✏️ **Cách sử dụng**: Chỉnh sửa file này bằng bất kỳ text editor nào (Notepad, VS Code, ...).
> Thêm, sửa, xóa các mục theo nhu cầu dự án. AI sẽ áp dụng ngay lần tạo TC tiếp theo.

---

## 1. Quy tắc chung về viết test case

<!-- Thêm quy tắc chung của dự án tại đây -->
<!-- Ví dụ: -->

- Mỗi test case phải có ít nhất 2 bước thực hiện (Action + ExpectedResults)
- Tên test case phải viết theo format: [Chức năng] Mô tả ngắn gọn
- Expected Results phải mô tả cụ thể giá trị, không dùng từ "đúng", "đủ" mà không giải thích

## 2. Quy tắc về Priority

<!-- Ví dụ: -->

- Tất cả test case liên quan đến xác thực (login, OTP, token) phải đặt Priority = High
- Test case liên quan đến hiển thị UI thuần túy (không logic) đặt Priority = Low

## 3. Quy tắc về môi trường test

<!-- Ví dụ: -->

- Luôn test trên 2 môi trường: Web (Chrome) và Mobile App (iOS + Android)
- Nếu chức năng có API, phải có test case kiểm tra response code (200, 400, 401, 500)

## 4. Quy tắc về dữ liệu test

<!-- Ví dụ: -->

- Không dùng dữ liệu thật (tên khách hàng, số điện thoại thật) trong test case
- Sử dụng format dữ liệu mẫu: SĐT = 0901234567, Email = test@example.com

## 5. Quy tắc riêng của đối tác / dự án

<!-- 
Mỗi dự án đối tác có thể có quy tắc riêng. Thêm tại đây.
Ví dụ:
-->

### Dự án MB (MBBank)
- Mọi test case liên quan đến OTP phải test cả trường hợp OTP hết hạn (timeout 60s)
- Trường số tiền phải test với format có dấu phẩy (1,000,000 VND)
- Test case gửi tin nhắn SMS phải kiểm tra giới hạn 160 ký tự

### Dự án XYZ (Template — xóa hoặc thay thế)
- [Thêm quy tắc riêng tại đây]

## 6. Các trường hợp bắt buộc phải test

<!-- Liệt kê các case LUÔN phải có, bất kể chức năng nào -->

- Trường hợp user chưa đăng nhập truy cập chức năng yêu cầu auth
- Trường hợp mất kết nối mạng giữa chừng thao tác
- Trường hợp session hết hạn
- Trường hợp nhập ký tự đặc biệt (<, >, &, ", ') vào các trường input

## 7. Các trường hợp KHÔNG cần test

<!-- Liệt kê các case có thể bỏ qua -->

- Không cần test trên trình duyệt IE (Internet Explorer)
- Không cần test responsive trên màn hình < 320px

---

> 💡 **Mẹo**: Bạn có thể tạo nhiều file custom rules cho các dự án khác nhau,
> ví dụ: `custom-rules-mb.md`, `custom-rules-xyz.md`.
> Khi tạo test case, chỉ cần nói: "Dùng rules của dự án MB" và AI sẽ đọc file tương ứng.
