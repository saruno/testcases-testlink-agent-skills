# Excel Template Reference (v2)

## Template File

Template mẫu: `assets/TestLinkUploadTemplate_v2.xlsx`

Copy template này cho user khi họ cần file mẫu trống.

## Column Schema

| Column | Required | Description |
|--------|----------|-------------|
| TestSuite | No | Suite name. Chỉ điền dòng TC đầu tiên mỗi suite. |
| ExternalID | No | ID tham chiếu từ TestLink |
| Name | Yes | Tên test case. Chỉ điền dòng đầu. |
| Summary | Yes | Mô tả tổng quan TC |
| Importance | No | `High` / `Medium` / `Low` (hoặc `3`/`2`/`1`) |
| PreCondition | No | Điều kiện tiên quyết |
| Action | Yes | Bước thực hiện (mỗi dòng = 1 step) |
| ExpectedResults | Yes | Kết quả mong đợi |

## Row Convention

- Row with **Name** value → starts new test case
- Row with **TestSuite** value → starts new suite group
- Row with only **Action + ExpectedResults** → additional step of current TC
- **TestSuite** only on first TC row of each group — leave blank for rest

## Importance Mapping

| Excel value | TestLink XML value |
|-------------|-------------------|
| High / Cao / 3 | 3 |
| Medium / Trung bình / TB / 2 | 2 (default) |
| Low / Thấp / 1 | 1 |

## Data Example

| TestSuite | ExternalID | Name | Summary | Importance | PreCondition | Action | ExpectedResults |
|-----------|------------|------|---------|------------|--------------|--------|-----------------|
| XÁC THỰC | 5012 | Đăng nhập OK | Kiểm tra login | High | Có tài khoản | Mở APP | Hiển thị login |
| | | | | | | Nhập đúng | Login OK |
| | 5013 | Đăng nhập Fail | Sai password | Medium | | Nhập sai pass | Báo lỗi |
