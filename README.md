# 🧪 TestCases & TestLink Agent Skills

Bộ công cụ AI tự động tạo, quản lý và export Test Case cho TestLink.

> **Dành cho QC/Tester** — Bạn chỉ cần cung cấp tài liệu yêu cầu (BRD), còn AI sẽ lo phần còn lại.

---

## 📋 Mục lục

- [Yêu cầu hệ thống](#-yêu-cầu-hệ-thống)
- [Cài đặt từ đầu](#-cài-đặt-từ-đầu-step-by-step)
- [Chuẩn bị dữ liệu đầu vào](#-chuẩn-bị-dữ-liệu-đầu-vào)
- [Skills có gì?](#-skills-có-gì)
- [Cách dùng với từng Agent](#-cách-dùng-với-từng-agent)
- [Custom Rules cho dự án](#-custom-rules-cho-dự-án)
- [Excel Template cho TestLink](#-excel-template-cho-testlink)
- [Workflow hoàn chỉnh](#-workflow-hoàn-chỉnh)
- [Câu hỏi thường gặp](#-câu-hỏi-thường-gặp)

---

## 💻 Yêu cầu hệ thống

| Thành phần | Phiên bản | Bắt buộc? |
|-----------|-----------|-----------|
| Python | 3.10 trở lên | ✅ Bắt buộc |
| AI Agent (Antigravity / Claude Code / Codex) | Bất kỳ | ✅ Ít nhất 1 |
| Atlassian MCP (nếu BRD trên Confluence) | — | ⚠️ Tùy chọn |

---

## 🚀 Cài đặt từ đầu (Step-by-step)

### Bước 1: Cài Python

> Nếu bạn đã có Python 3.10+, bỏ qua bước này.

**Windows:**
1. Vào trang https://www.python.org/downloads/
2. Tải bản **Python 3.12** (hoặc mới hơn)
3. Chạy file cài đặt
4. ⚠️ **QUAN TRỌNG**: Tick ✅ **"Add Python to PATH"** ở màn hình đầu tiên
5. Nhấn **Install Now**
6. Kiểm tra: mở **Command Prompt** (gõ `cmd` trong Start) và chạy:

```
python --version
```

Kết quả hiện `Python 3.12.x` là OK.

### Bước 2: Cài thư viện cần thiết

Mở **Command Prompt** hoặc **Terminal**, chạy:

```shell
pip install pandas openpyxl lxml
```

> Đây là 3 thư viện Python mà các script chuyển đổi cần dùng.

### Bước 3: Clone repo này

```shell
git clone https://github.com/saruno/testcases-testlink-agent-skills.git
```

Hoặc tải ZIP từ GitHub rồi giải nén.

### Bước 4: Cấu hình cho Agent

Xem phần [Cách dùng với từng Agent](#-cách-dùng-với-từng-agent) bên dưới.

---

## 📝 Chuẩn bị dữ liệu đầu vào

### Bắt buộc

Trước khi tạo test case, bạn **phải có**:

| Tài liệu | Mô tả | Định dạng được hỗ trợ |
|-----------|--------|----------------------|
| **BRD** (Business Requirements Document) | Mô tả nghiệp vụ chức năng | `.md`, `.pdf`, hoặc link Confluence |
| **Requirements** | Yêu cầu chi tiết gồm: | `.md`, `.pdf`, hoặc link Confluence |
| — Functional Requirements | Yêu cầu chức năng | |
| — Non-functional Requirements | Hiệu năng, bảo mật, ... | |
| — Users & Roles | Ai dùng? Quyền gì? | |

### Tùy chọn (nên có)

| Tài liệu | Mô tả | Lợi ích |
|-----------|--------|---------|
| **UI/UX mockup** | Thiết kế giao diện | AI tạo test step chính xác hơn |
| **API spec** | Danh sách API endpoints | Tạo được TC cho API testing |
| **Custom Rules** | Quy tắc riêng dự án | Xem phần Custom Rules bên dưới |

### Sử dụng link Confluence

Nếu BRD/Requirements nằm trên Confluence, bạn cần:
1. Cài đặt **Atlassian MCP** cho agent của bạn
2. Cung cấp link Confluence trong prompt, ví dụ:
   ```
   Tạo test case cho BRD tại: https://yoursite.atlassian.net/wiki/spaces/S/pages/123456
   ```

---

## 🔧 Skills có gì?

### Skill 1: `test-cases` — Tạo Test Case từ BRD

**Chức năng:**
- Đọc BRD/Requirements → phân tích → tạo test case tự động
- Phân loại test case: Functional, Edge Case, Error Handling, State Transition
- Mỗi TC có: ID, tiêu đề, precondition, steps, expected result, priority
- Export thêm TestLink Excel (khi yêu cầu `--testlink`)
- Cập nhật TC khi BRD thay đổi (khi yêu cầu `--update`)

**Logic tạo test case:**
- AI đọc BRD → trích xuất từng requirement
- Mỗi requirement → ít nhất 1 TC happy path + edge cases + error cases
- Validate: mỗi requirement phải có TC tương ứng (Coverage Matrix)
- Nếu thiếu → AI tự bổ sung
- Priority: dựa trên mức độ ảnh hưởng (core flow = High, UI = Low)

**Edge cases được xử lý:**
- Input trống, null, quá dài
- Giá trị biên (min, max, zero, negative)
- Ký tự đặc biệt (< > & " ')
- Mất kết nối mạng giữa chừng
- Session hết hạn
- Truy cập không có quyền

### Skill 2: `testlink-converter` — Chuyển đổi Excel ↔ XML ↔ Markdown

**Chức năng:**
- **Excel → XML**: Để import vào TestLink
- **XML → Excel**: Để chỉnh sửa test case đã export từ TestLink
- **Excel → Markdown**: Để review/tài liệu hóa

**3 chế độ xuất XML:**
- **Auto**: Tự detect từ cột TestSuite trong Excel
- **Testcases only**: Bỏ qua TestSuite, xuất flat list
- **Testsuite forced**: Gom tất cả TC vào 1 suite với tên chỉ định

---

## 🤖 Cách dùng với từng Agent

### Agent 1: Antigravity (Google) — ⭐ Ưu tiên

Antigravity hỗ trợ workflow sẵn. Copy thư mục này vào project:

**Cấu hình:**
1. Copy `skills/` vào `.agent/skills/` trong project của bạn
2. Copy `workflows/` vào `.agent/workflows/` trong project của bạn

```
your-project/
├── .agent/
│   ├── skills/
│   │   ├── test-cases/          ← copy từ skills/test-cases/
│   │   └── testlink-converter/  ← copy từ skills/testlink-converter/
│   └── workflows/
│       └── testlink-export.md   ← copy từ workflows/
├── docs/
│   └── your-brd.md
└── tests/                       ← output sẽ được tạo ở đây
```

**Sử dụng:**

```
# Full pipeline — từ BRD đến XML
/testlink-export

# Chỉ tạo test case + Excel
/testlink-export generate docs/your-brd.md

# Chỉ convert Excel sang XML
/testlink-export convert tests/feature-testlink.xlsx

# Cập nhật khi BRD thay đổi
/testlink-export update docs/your-brd-v2.md
```

Hoặc gõ trực tiếp:

```
Tạo test case cho testlink từ BRD docs/your-brd.md
```

---

### Agent 2: Claude Code

**Cấu hình:**
1. Copy `skills/` vào `.claude/skills/` trong project
2. Tạo file workflow theo chuẩn Claude Code

```
your-project/
├── .claude/
│   └── skills/
│       ├── test-cases/
│       └── testlink-converter/
```

**Sử dụng (gõ trong Claude Code):**

```
# Tạo test case
Tạo test case từ BRD tại docs/your-brd.md --testlink

# Chỉ convert
Convert file tests/feature-testlink.xlsx sang XML, testsuite tên "Xác thực"

# Cập nhật
Cập nhật testcase --update @tests/feature-test-cases.md
```

**Workflow thủ công cho Claude Code:**

Vì Claude Code chưa có slash commands như Antigravity, thực hiện theo thứ tự:

1. Cho AI đọc BRD: `Đọc file docs/your-brd.md`
2. Tạo TC: `Tạo test case cho testlink từ BRD trên`
3. Chờ AI tạo MD + JSON + Excel
4. Convert: `Convert file tests/feature-testlink.xlsx sang XML, testsuite tên "Tên Suite"`
5. Kiểm tra file XML → import vào TestLink

---

### Agent 3: Codex (OpenAI)

**Cấu hình:**
1. Copy `skills/` vào thư mục agents/instructions của Codex
2. Tham chiếu trong system prompt hoặc instructions file

**Sử dụng (gõ trong Codex):**

```
# Bước 1: Yêu cầu đọc skill
Đọc file skills/test-cases/SKILL.md và tạo test case từ docs/your-brd.md cho testlink

# Bước 2: Convert
Đọc file skills/testlink-converter/SKILL.md và convert tests/feature-testlink.xlsx sang XML
```

**Workflow thủ công cho Codex:**

1. Gửi BRD + yêu cầu: `Dựa trên hướng dẫn trong skills/test-cases/SKILL.md, tạo test case cho BRD này cho testlink`
2. Kiểm tra output (MD + JSON + Excel)
3. Gửi yêu cầu convert: `Dựa trên skills/testlink-converter/SKILL.md, convert file Excel vừa tạo sang XML`
4. Import XML vào TestLink

---

### Agent khác (Cursor, Windsurf, Cline, ...)

**Nguyên tắc chung:**
1. Copy `skills/` vào vị trí instructions/rules của agent đó
2. Thực hiện workflow 2 bước:

**Bước 1 — Tạo Test Case:**
```
Đọc hướng dẫn tại skills/test-cases/SKILL.md.
Dựa trên BRD tại [đường dẫn], tạo test case cho testlink.
Chạy script: python skills/test-cases/scripts/generate_testlink_excel.py <json> <xlsx>
```

**Bước 2 — Convert sang XML:**
```
Đọc hướng dẫn tại skills/testlink-converter/SKILL.md.
Convert file [xlsx] sang XML với testsuite tên "[tên suite]".
Chạy: python skills/testlink-converter/scripts/converter.py <xlsx> <sheet> --mode testsuite --suite-name "[tên]"
```

---

## 📐 Custom Rules cho dự án

Mỗi dự án/đối tác có quy tắc viết test case riêng. Bạn có thể tùy chỉnh bằng cách chỉnh sửa file:

```
skills/test-cases/assets/custom-rules.md
```

### Cách chỉnh sửa

1. Mở file `skills/test-cases/assets/custom-rules.md` bằng bất kỳ editor nào (Notepad, VS Code)
2. File đã có sẵn **7 mục template** với ví dụ
3. Sửa/thêm quy tắc theo dự án của bạn
4. Lưu file — AI sẽ tự áp dụng lần tạo TC tiếp theo

### Các mục bạn có thể tùy chỉnh

| Mục | Ví dụ |
|-----|-------|
| **Quy tắc chung** | "Mỗi TC phải có ít nhất 2 bước" |
| **Priority** | "TC liên quan OTP luôn High" |
| **Môi trường test** | "Test trên Chrome + MBRO App" |
| **Dữ liệu test** | "SĐT mẫu: 0901234567" |
| **Quy tắc đối tác** | "MB: test OTP timeout 60s" |
| **Cases bắt buộc** | "Luôn test mất mạng giữa chừng" |
| **Cases không cần** | "Không test trên IE" |

### Nhiều dự án?

Tạo file riêng cho từng dự án:
```
skills/test-cases/assets/custom-rules.md        ← mặc định
skills/test-cases/assets/custom-rules-mb.md      ← dự án MB
skills/test-cases/assets/custom-rules-xyz.md     ← dự án XYZ
```

Khi tạo TC, nói: *"Dùng rules dự án MB"* — AI sẽ đọc file tương ứng.

---

## 📊 Excel Template cho TestLink

### Format file Excel

File Excel phải theo cấu trúc **TestLinkUploadTemplate_v2**:

| Cột | Bắt buộc? | Mô tả |
|-----|-----------|-------|
| **TestSuite** | Không | Tên nhóm test. Chỉ ghi ở dòng TC đầu tiên mỗi nhóm |
| **ExternalID** | Không | ID tham chiếu từ TestLink |
| **Name** | ✅ Có | Tên test case. Chỉ ghi ở dòng đầu |
| **Summary** | ✅ Có | Mô tả ngắn |
| **Importance** | Không | `High` / `Medium` / `Low` |
| **PreCondition** | Không | Điều kiện tiên quyết |
| **Action** | ✅ Có | Bước thực hiện (mỗi dòng = 1 bước) |
| **ExpectedResults** | ✅ Có | Kết quả mong đợi |

### Ví dụ dữ liệu

| TestSuite | ExternalID | Name | Summary | Importance | PreCondition | Action | ExpectedResults |
|-----------|------------|------|---------|------------|--------------|--------|-----------------|
| XÁC THỰC | | Đăng nhập OK | Kiểm tra login | High | Có tài khoản | Mở APP | Hiển thị login |
| | | | | | | Nhập đúng user/pass | Login thành công |
| | | Đăng nhập Fail | Sai password | Medium | | Nhập sai pass | Báo lỗi |

> **Quy tắc quan trọng**: Cột `TestSuite` chỉ điền ở dòng đầu tiên của mỗi nhóm. Các dòng sau để trống.

### File mẫu

Bạn có thể lấy file mẫu trống tại:
```
skills/testlink-converter/assets/TestLinkUploadTemplate_v2.xlsx
```

---

## 🔄 Workflow hoàn chỉnh

### Pipeline: Từ BRD → Import TestLink

```
📄 BRD / Requirements
       │
       ▼
┌──────────────────┐
│ Skill: test-cases │  AI đọc BRD → tạo test case
│   Output:         │
│   ├── .md         │  ← File review cho QC
│   ├── .json       │  ← File trung gian
│   └── .xlsx       │  ← File cho TestLink
└────────┬─────────┘
         │
         ▼
┌──────────────────────┐
│ Skill: testlink-     │  Convert Excel → XML
│ converter            │
│   Output:            │
│   └── .xml           │  ← File import TestLink
└────────┬─────────────┘
         │
         ▼
   📥 Import vào TestLink
```

### Các kịch bản sử dụng

#### Kịch bản 1: Tạo mới lần đầu

```
Bạn: Tạo test case cho testlink từ BRD tại docs/brd.md, testsuite "Quản lý tin nhắn SMS"
AI: → Tạo MD + JSON + Excel → Convert XML → Báo cáo
```

#### Kịch bản 2: BRD thay đổi, cập nhật TC

```
Bạn: BRD đã update, cập nhật testcase --update @tests/feature-test-cases.md
AI: → Đọc TC cũ → So sánh → Tạo Changelog → Cập nhật MD + Excel + XML
```

#### Kịch bản 3: Chỉ convert file Excel có sẵn

```
Bạn: Convert file tests/data.xlsx sang XML, testsuite tên "Authentication"
AI: → Chạy converter → Xuất XML
```

#### Kịch bản 4: Export từ TestLink ra Excel để sửa

```
Bạn: Chuyển file testcases.xml sang Excel
AI: → Chạy testlinkxml2excel.py → Tạo file .xlsx
```

---

## ❓ Câu hỏi thường gặp

### Q: Tôi không biết gì về lập trình, có dùng được không?
**A:** Có! Bạn chỉ cần cài Python (theo hướng dẫn trên) và cung cấp file BRD. AI sẽ tự chạy script.

### Q: BRD của tôi nằm trên Confluence, làm sao?
**A:** Cung cấp link Confluence trong prompt. Agent cần cài Atlassian MCP để đọc được. Hỏi DevOps/Lead của bạn để setup.

### Q: Tôi muốn thêm quy tắc riêng cho dự án mới?
**A:** Sửa file `skills/test-cases/assets/custom-rules.md` hoặc tạo file mới `custom-rules-<tên dự án>.md`.

### Q: File Excel tôi có sẵn rồi, chỉ muốn convert sang XML?
**A:** Nói: *"Convert file path/to/file.xlsx sang XML"* — AI sẽ chỉ chạy skill converter.

### Q: Test case bị sai, tôi muốn sửa rồi re-export?
**A:** Sửa file Excel → nói *"Convert lại file Excel này sang XML"*.

### Q: Cài pip install bị lỗi?
**A:** Thử: `python -m pip install pandas openpyxl lxml`. Nếu vẫn lỗi, kiểm tra Python đã được add vào PATH chưa.

### Q: Tôi dùng Mac/Linux, có chạy được không?
**A:** Có. Cài Python 3.10+ và pip install tương tự. Mọi script đều cross-platform.

---

## 📁 Cấu trúc thư mục

```
testcases-testlink-agent-skills/
├── README.md                              ← File này
├── skills/
│   ├── test-cases/                        ← Skill tạo test case
│   │   ├── SKILL.md                       ← Hướng dẫn cho AI
│   │   ├── assets/
│   │   │   └── custom-rules.md            ← ✏️ QC sửa file này
│   │   ├── scripts/
│   │   │   ├── generate_testlink_excel.py ← Script tạo Excel
│   │   │   └── requirements.txt
│   │   └── references/                    ← Tài liệu chi tiết
│   │       ├── create-workflow.md
│   │       ├── update-workflow.md
│   │       ├── testlink-json-schema.md
│   │       ├── testing-principles.md
│   │       └── testing-patterns.md
│   └── testlink-converter/                ← Skill convert formats
│       ├── SKILL.md
│       ├── assets/
│       │   └── TestLinkUploadTemplate_v2.xlsx  ← 📋 Template mẫu
│       ├── scripts/
│       │   ├── converter.py               ← Excel → XML / Markdown
│       │   ├── testlinkxml2excel.py        ← XML → Excel
│       │   └── requirements.txt
│       └── references/
│           ├── excel2xml-guide.md
│           ├── xml2excel-guide.md
│           ├── excel2md-guide.md
│           └── excel-template.md
└── workflows/
    └── testlink-export.md                 ← Workflow cho Antigravity
```

---

## 📄 License

MIT
