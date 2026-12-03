<p align="center">
  <img src="assets/images/logo.png" alt="Logo HanziGo" width="112" />
</p>

# HanziGo · Hán Ngữ Xanh

**Ứng dụng học tiếng Trung cho người Việt, kết hợp lộ trình HSK, luyện tập có phản hồi và hệ thống quản trị nội dung.**

*A Chinese-learning application with Flutter Web, a FastAPI backend, Gemini-assisted practice, and a responsive admin portal.*

[![Integration tests](https://github.com/Tsukiezz/-Practice-Chinese/actions/workflows/admin-tests.yml/badge.svg?branch=main)](https://github.com/Tsukiezz/-Practice-Chinese/actions/workflows/admin-tests.yml)

**[Trải nghiệm website](https://hanzigo-chinese-learning.vercel.app)** · **[Cổng quản trị](https://hanzigo-chinese-learning.vercel.app/admin)** · **[Lịch sử phát triển](https://github.com/Tsukiezz/-Practice-Chinese/commits/main/)**

## Xem nhanh dự án

HanziGo giúp người học tra từ, luyện chữ Hán, học theo bài và theo dõi kết quả trong cùng một ứng dụng. Quản trị viên quản lý nội dung, tài khoản và phúc khảo trên cổng riêng; dữ liệu học tập được lưu qua backend và database.

| Nội dung | Thông tin |
|---|---|
| Loại dự án | Dự án học tập theo nhóm, có bản triển khai trực tuyến |
| Vai trò của Nguyên | Phát triển cổng Admin và API liên quan; tích hợp, kiểm thử và hoàn thiện hệ thống |
| Frontend học viên | Flutter / Dart, triển khai Web và PWA |
| Frontend quản trị | HTML, CSS, JavaScript; giao diện responsive |
| Backend | Python 3.13, FastAPI, REST API |
| Dữ liệu | SQLite khi phát triển; Turso / libSQL trên bản online |
| Tích hợp | Google Gemini, Brevo email OTP, SePay |
| Triển khai và kiểm thử | Vercel, GitHub Actions, unittest, Playwright, Flutter test |

### Đóng góp của tôi — Nguyên / [Tsukiezz](https://github.com/Tsukiezz)

Đây là sản phẩm của nhóm. Phần tôi phụ trách tập trung vào **quản trị và tích hợp backend**:

- **Dashboard và tài khoản:** thống kê từ dữ liệu thật, tìm kiếm/lọc người dùng, khóa/mở khóa, đổi quyền và thu hồi phiên khi cần.
- **Quản lý nội dung:** CRUD từ vựng, dữ liệu nét viết và đề thi; kiểm tra đầu vào, ngăn xóa dữ liệu đang được tham chiếu, xử lý xung đột khi hai người cùng sửa.
- **Cấu hình AI và phúc khảo:** cấu hình model/prompt ở server; duyệt yêu cầu phúc khảo, lưu điểm gốc, điểm điều chỉnh, lý do và lịch sử thao tác.
- **Hoàn thiện hệ thống:** tích hợp các module học viên với API, củng cố xác thực/OTP, tối ưu đường gọi AI và bổ sung kiểm thử tự động, triển khai GitHub/Vercel.

Phân công tích hợp của nhóm: **Kiệt** — nền ứng dụng học viên/backend; **Tuyến** — giao diện đăng nhập/đăng ký; **Vy** — từ vựng; **Trung** — viết tay, ngữ pháp và bài thi viết; **Nguyên** — Admin và tích hợp. Các module được hoàn thiện chung qua các lần tích hợp. Xem [bảng đối chiếu chức năng Admin](docs/NGUYEN_ACCEPTANCE.md), có các ghi nhận theo từng thời điểm.

## Chức năng chính

| Nhóm chức năng | Người dùng có thể làm gì? |
|---|---|
| Tài khoản | Đăng ký và khôi phục mật khẩu bằng email OTP; đăng nhập, quản lý hồ sơ và phiên |
| Từ vựng HSK | Tra chữ Hán, pinyin, nghĩa Việt; lọc HSK 1–6 và chủ đề; lưu sổ tay, ôn flashcard |
| Bài học và luyện tập | Học theo bài, luyện nghe/đọc/viết, xem lịch sử và tiến độ cá nhân |
| Chữ Hán | Vẽ trên canvas để tra chữ hoặc luyện nét theo dữ liệu mẫu; xem gợi ý thứ tự nét |
| Trợ lý AI | Dịch, phân tích ngữ pháp, hỗ trợ bài viết và hội thoại học tập qua Gemini |
| Bài thi và kết quả | Làm bài, xem phản hồi và lịch sử; gửi yêu cầu phúc khảo để Admin xử lý |
| Quản trị | Quản lý tài khoản, kho từ, đề, cấu hình AI, kết quả, phúc khảo và nhật ký thao tác |
| Premium | Quyền lợi theo gói, voucher và luồng thanh toán SePay |

Kho nguồn HSK 2.0 có **5.000 mục nghĩa, tương ứng 4.993 cách viết**, được tổ chức theo **22 chủ đề**. Số thẻ trong database có thể khác do nội dung bổ sung. Xem [nguồn dữ liệu và phạm vi biên soạn](docs/HSK_VOCABULARY.md).

### Gợi ý trải nghiệm trong 3–5 phút

1. Mở [website](https://hanzigo-chinese-learning.vercel.app), thử tra **你好** và xem chữ Hán, pinyin, nghĩa.
2. Tạo tài khoản bằng email nhận được OTP; đăng nhập để lưu từ vào sổ tay và xem tiến độ riêng.
3. Mở luyện chữ hoặc bài học để xem cách ứng dụng nhận dữ liệu và trả phản hồi.
4. Xem mã nguồn [giao diện Admin](admin/) và [API](backend/main.py) để đối chiếu phần quản trị. Cổng Admin yêu cầu tài khoản được cấp quyền; repository không cung cấp tài khoản quản trị dùng chung.

Gemini, email và thanh toán cần cấu hình nhà cung cấp hợp lệ; thời gian phản hồi và khả năng sử dụng phụ thuộc hạn mức dịch vụ. Có thể cài website lên màn hình chính theo [hướng dẫn PWA](docs/ANDROID.md).

## Kiến trúc và quyết định kỹ thuật

![Kiến trúc HanziGo: Flutter Web và cổng Admin kết nối FastAPI, Turso, Gemini, Brevo và SePay](docs/images/architecture.png)

- **Cùng domain:** Flutter Web và cổng Admin gọi FastAPI trên cùng origin; ứng dụng dùng một backend và dữ liệu thống nhất.
- **Database bền vững:** bản online dùng Turso / libSQL; môi trường phát triển có thể dùng SQLite. Dữ liệu không phụ thuộc filesystem tạm của hàm Vercel.
- **Phân quyền tại server:** API Admin xác minh phiên và vai trò cho từng yêu cầu.
- **Giữ tính nhất quán:** thay đổi điểm/phúc khảo đi cùng lịch sử và audit trong transaction; trường `version` phát hiện thao tác lưu từ dữ liệu cũ và trả `409`.
- **AI qua backend:** khóa API chỉ nằm ở server. Kết nối HTTP được tái sử dụng; bản dịch có cache ngắn hạn theo tài khoản/phiên khách và gộp yêu cầu trùng đang chạy. Cache RAM thuộc từng instance, giới hạn dung lượng và mất khi cold start.

### Bảo vệ tài khoản và kết quả học

- Mật khẩu được băm PBKDF2-SHA256 với salt riêng; database lưu hash của token phiên.
- OTP hết hạn sau 10 phút, dùng một lần, lưu HMAC-SHA256 gắn email/mục đích; giới hạn gửi lại và nhập sai được lưu trong database chung. Đặt lại mật khẩu sẽ thu hồi các phiên.
- Đáp án và rubric của bài thi chưa nộp được giữ trên server. Điểm nhận dạng chữ, điểm luyện nét và đánh giá phát âm được phân biệt theo nguồn; kết quả chưa đánh giá được không được biến thành điểm đạt.

Chi tiết: [email và bảo mật OTP](docs/EMAIL_OTP_SETUP.md), [phạm vi đánh giá học tập](docs/ASSESSMENT_VALIDATION.md).

## Chạy trên máy cá nhân

Yêu cầu: **Git, Python 3.13 và Flutter 3.47.2** (phiên bản Flutter dùng trong CI). Lệnh dưới đây dành cho **PowerShell**, chạy từ một bản clone mới.

### 1. Lấy source và cài thư viện

```powershell
git clone https://github.com/Tsukiezz/-Practice-Chinese.git HanziGo
cd HanziGo

python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Copy-Item backend/.env.example backend/.env

flutter pub get
flutter build web --no-wasm-dry-run
```

### 2. Cấu hình dịch vụ trong `backend/.env`

| Biến | Khi nào cần? |
|---|---|
| `GEMINI_API_KEY`, `GEMINI_MODEL` | Khi dùng dịch, nhận dạng và phản hồi AI |
| `BREVO_API_KEY`, `SMTP_FROM` | Gửi OTP qua Brevo với người gửi đã xác minh; có thể dùng SMTP thay thế |
| `OTP_HASH_SECRET` | Bí mật riêng, ít nhất 32 ký tự ngẫu nhiên; bắt buộc trên Vercel, nên đặt ổn định cả khi chạy local |
| `TURSO_DATABASE_URL`, `TURSO_AUTH_TOKEN` | Chỉ khi chủ động dùng database cloud; để trống khi chạy SQLite local |
| `SEPAY_MERCHANT_ID`, `SEPAY_SECRET_KEY`, `SEPAY_PUBLIC_URL` | Chỉ khi cấu hình luồng thanh toán của riêng bạn |

File mẫu mô tả thêm các tùy chọn. Giữ giá trị thật trong môi trường riêng; không đưa `.env` hoặc khóa vào Git. Chức năng gửi OTP/AI cần dịch vụ đã cấu hình để chạy đầy đủ.

### 3. Tạo dữ liệu local và khởi động

```powershell
# Dùng database local cho các lệnh trong terminal này.
$env:DATABASE_PATH = Join-Path (Get-Location) 'backend/hanzi_go.db'
$env:TURSO_DATABASE_URL = ''
$env:TURSO_AUTH_TOKEN = ''

.\.venv\Scripts\python.exe backend/seed.py
.\.venv\Scripts\python.exe backend/vocabulary_catalog.py
.\.venv\Scripts\python.exe backend/listening_demo.py --publish

$env:WEB_APP_DIR = (Resolve-Path build/web).Path
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --host 127.0.0.1 --port 8010
```

Truy cập **http://127.0.0.1:8010** để dùng ứng dụng, **http://127.0.0.1:8010/admin** để mở Admin và **http://127.0.0.1:8010/docs** để xem Swagger API. Seed chỉ tạo nội dung mẫu; không tạo sẵn người dùng hay điểm học tập. Các đề đọc mẫu ở trạng thái nháp cần được Admin xuất bản.

Muốn tạo Admin cho database local, dừng server hoặc mở terminal có cùng cấu hình database rồi chạy:

```powershell
.\.venv\Scripts\python.exe backend/create_admin.py
```

Công cụ hỏi tên, email và mật khẩu, không ghi đè tài khoản đã tồn tại. Dùng tài khoản này tại `/admin`.

## Kiểm thử và bằng chứng

[GitHub Actions](https://github.com/Tsukiezz/-Practice-Chinese/actions/workflows/admin-tests.yml) chạy backend trên **SQLite / libSQL**, kiểm tra Admin bằng trình duyệt và kiểm tra luồng web tích hợp. Job Flutter chạy phân tích mã, unit/widget tests và build web.

Lần đối chiếu local ngày **02/12/2026**: **253/253 backend tests đạt trên SQLite và 253/253 trên libSQL**. Đây là kiểm thử chức năng phần mềm, không phải công bố độ chính xác sư phạm của AI. Badge phía trên dẫn tới kết quả CI của nhánh `main`.

```powershell
# Runner dùng database tạm, tách cấu hình khỏi dữ liệu thật.
.\.venv\Scripts\python.exe scripts/run_backend_tests.py

$env:HANZIGO_DB_DRIVER = 'libsql'
.\.venv\Scripts\python.exe scripts/run_backend_tests.py
Remove-Item Env:HANZIGO_DB_DRIVER

flutter analyze --no-fatal-infos
flutter test

# Cần build/web từ bước cài đặt để kiểm tra web tích hợp.
.\.venv\Scripts\python.exe -m playwright install chromium
$env:WEB_APP_DIR = (Resolve-Path build/web).Path
.\.venv\Scripts\python.exe scripts/run_backend_tests.py --smoke-browser
.\.venv\Scripts\python.exe scripts/run_backend_tests.py --smoke-unified
```

Các ca kiểm thử bao gồm phân quyền, OTP, cách ly dữ liệu theo tài khoản, xung đột phiên bản, ràng buộc nội dung, phản hồi AI không hợp lệ và phúc khảo. Runner giả lập dịch vụ ngoài trong các ca liên quan; CI không chứng minh nhà cung cấp đang hoạt động hoặc giao dịch thanh toán thật đã hoàn tất.

## Đọc mã nguồn và tài liệu

```text
lib/                    Flutter: màn hình, widget, model và lớp gọi API
admin/                  Cổng quản trị HTML/CSS/JavaScript
backend/                FastAPI, nghiệp vụ, database và kiểm thử backend
backend/data/           Dữ liệu từ vựng, bài học và nét chữ đóng gói
api/index.py            Điểm vào FastAPI trên Vercel
web/                    Cấu hình Web/PWA và tích hợp đăng nhập web
scripts/                Build, kiểm thử và công cụ hỗ trợ
test/                   Kiểm thử Flutter
docs/                   Tài liệu chức năng, tích hợp và vận hành
.github/workflows/      CI trên GitHub Actions
```

| Muốn tìm hiểu | Tài liệu |
|---|---|
| API Admin và bàn giao tích hợp | [ADMIN_HANDOFF](docs/ADMIN_HANDOFF.md) — có ghi nhận lịch sử |
| Các module đã tích hợp | [INTEGRATION_TEST](docs/INTEGRATION_TEST.md) |
| Nguồn dữ liệu HSK và bài học | [HSK_VOCABULARY](docs/HSK_VOCABULARY.md), [HSK_LESSONS](docs/HSK_LESSONS.md) |
| AI và giới hạn đánh giá | [ASSESSMENT_VALIDATION](docs/ASSESSMENT_VALIDATION.md), [AI_TROUBLESHOOTING](docs/AI_TROUBLESHOOTING.md) |
| Triển khai và cấu hình dịch vụ | [VERCEL_HANDOFF](docs/VERCEL_HANDOFF.md), [EMAIL_OTP_SETUP](docs/EMAIL_OTP_SETUP.md), [SEPAY_GATEWAY](docs/SEPAY_GATEWAY.md) |
| Hội thoại hỗ trợ và cài PWA | [SUPPORT_CHAT](docs/SUPPORT_CHAT.md), [ANDROID](docs/ANDROID.md) |

## Phạm vi hiện tại và hướng phát triển

- Bản demo chính là **Web/PWA**. Repository có cấu trúc Flutter đa nền tảng; việc phát hành lên App Store/Google Play chưa nằm trong phạm vi bàn giao. PWA cần mạng cho API và AI.
- Phản hồi AI hỗ trợ người học và có thể sai. Nghĩa Việt có hỗ trợ AI và rà soát mẫu; cần giáo viên kiểm định thêm. Chưa có bộ nhãn giáo viên độc lập để công bố độ chính xác chấm bài.
- Hướng tiếp theo: bổ sung tập bài chuẩn có giáo viên chấm, theo dõi độ trễ/lỗi AI và kiểm thử tải trước khi mở rộng số người dùng.

Nhánh triển khai chính là **`main`**. Thay đổi mới được thực hiện trên nhánh riêng và đưa vào `main` qua Pull Request. Dữ liệu cá nhân, database local, khóa dịch vụ và bản xuất báo cáo được giữ ngoài repository.

Tài nguyên bên thứ ba có thông tin nguồn/giấy phép tại [assets/licenses](assets/licenses/) và [assets/fonts/OFL.txt](assets/fonts/OFL.txt); tham khảo thêm tài liệu dữ liệu HSK trước khi tái sử dụng.
