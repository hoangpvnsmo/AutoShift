# AutoShift 5.0

Ứng dụng nội bộ lập lịch trực năm/tháng, điều chỉnh ổn định, đổi ca và cân bằng nghĩa vụ trực. Web dùng Vue 3, TypeScript, Element Plus; backend dùng FastAPI, SQLAlchemy, SQLite; tối ưu bằng CP-SAT và LNS/ALNS, kiểm tra bằng Independent Validator.

## Các loại lịch

- **V0:** kế hoạch nền năm, có revision sau REPLAN; giữ các revision cũ.
- **V1:** lịch tháng, cho phép REPAIR và công bố dự kiến nhiều lần. Chốt V1 mới tạo V2 trong cùng transaction.
- **V2:** lịch vận hành, đổi trực tiếp trên bảng và tự kiểm tra. Mở lại V1 rồi chốt lại sẽ thay toàn bộ V2 theo nghiệp vụ đã thống nhất.

Cân bằng năm dùng V1 đã chốt và V0 cho phần chưa chốt. V2 cung cấp biên vật lý, không tham gia ledger công bằng năm. Thêm giờ quy đổi hỗ trợ điều chỉnh nghĩa vụ còn lại; công cơ bản, công chuẩn và công vượt giữ cách tính hiện hành.

## Cài mới và chạy

Môi trường đã kiểm chứng: Python 3.14, bộ thư viện trong `requirements-web.txt`, Node tương thích Vite 7, npm theo lockfile.

```powershell
.\setup_autoshift.ps1
.\start_autoshift.ps1
```

Mở `http://127.0.0.1:8765`, API tại `/docs`. Dừng bằng `stop_autoshift.ps1`. Dùng `start_autoshift.ps1 -NoImport` khi chỉ chạy CSDL đã có; `-Dev` khi phát triển frontend.

Cài thủ công:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-web.txt
cd frontend
npm ci
npm run build
cd ..
.\.venv\Scripts\python.exe -m autoshift5 init
.\.venv\Scripts\python.exe -m uvicorn autoshift5.api:app --host 127.0.0.1 --port 8765
```

Build frontend xong **trước khi** khởi động backend. Backend đăng ký đường dẫn assets lúc tạo app; chạy build và khởi động đồng thời có thể gây trang trắng.

## Nâng cấp và backup

Không xóa CSDL khi nâng cấp. Lệnh `init` chạy migration chính thức, tự sao lưu DB cũ trước khi đổi schema và kiểm tra dữ liệu/FK/integrity. Migration từ chối khi có job đang hoạt động hoặc con trỏ V0 cũ không khớp; giữ backup để xử lý. Schema hiện tại: `0009`.

```powershell
.\.venv\Scripts\python.exe -m autoshift5 --db data/autoshift.db backup backups/truoc-nang-cap.db
.\.venv\Scripts\python.exe -m autoshift5 --db data/autoshift.db init
```

Backup dùng SQLite online backup, gồm WAL. Khi khôi phục, dừng app/worker rồi dùng backup và source tương ứng. Không chỉ chép file `.db` đang mở và bỏ qua WAL. Có thể chọn DB bằng `AUTOSHIFT_DB`.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/run_tests.py
cd frontend
npm test
npm run build
cd ..
.\.venv\Scripts\python.exe -X utf8 scripts/verify_project.py --node <duong-dan-node.exe>
```

Runner tổng hợp chạy backend, typecheck, Vitest, build, kiểm tra kiến trúc, tạo DB mới và E2E tuần tự. E2E cần Playwright/Chromium, nhận `PLAYWRIGHT_MODULE` và `CHROMIUM_PATH` khi dùng đường dẫn riêng. Chỉ chạy fixture ở cổng **8880**, xác minh DB trước thao tác. `--skip-backend` không đồng nghĩa backend được chạy lại.

Cài công cụ browser riêng, không thêm vào dependencies ứng dụng:

```powershell
npm install --prefix artifacts/qa-tools --no-save playwright
& .\artifacts\qa-tools\node_modules\.bin\playwright.cmd install chromium
$env:PLAYWRIGHT_MODULE = (Resolve-Path artifacts/qa-tools/node_modules/playwright).Path
.\.venv\Scripts\python.exe -X utf8 scripts/verify_project.py --node (Get-Command node.exe).Source
```

Benchmark: `scripts/benchmark_api.py`, `scripts/benchmark_refactor.py`, `scripts/benchmark_business.py`. Tham số, phạm vi đo và đối chứng nằm trong báo cáo refactor. Không sửa manifest/checkpoint để kế thừa chứng minh của mô hình đã thay đổi.

## Tài liệu bàn giao

| Tài liệu | Nội dung |
|---|---|
| [Kiến trúc](docs/ARCHITECTURE.md) | Các tầng, module và worker |
| [CSDL](docs/DATABASE.md) | ERD, bảng/cột, nguồn chính thức và migration |
| [Nghiệp vụ](docs/BUSINESS_WORKFLOW.md) | Năm/tháng, V0/V1/V2, REPAIR/REPLAN/đổi ca |
| [Rules và mục tiêu](docs/RULES_AND_OBJECTIVES.md) | Quy tắc, công thức, thứ tự tối ưu |
| [Audit](docs/refactor/AUDIT.md) · [Baseline](docs/refactor/BASELINE.md) | Bằng chứng trước khi sửa |
| [Kế hoạch](docs/refactor/REFACTOR_PLAN.md) | Quyết định từng giai đoạn |
| [Ma trận test](docs/refactor/TEST_MATRIX.md) | Kịch bản, test và kết quả thật |
| [Báo cáo cuối](docs/refactor/FINAL_REPORT.md) | Thay đổi, đo trước/sau và giới hạn |

`input/`, `config/`, `run_autoshift.py` và `python -m validator` tiếp tục phục vụ Excel/CLI. Tài liệu 4.x và báo cáo thử nghiệm cũ là hồ sơ lịch sử. DB, checkpoint, backup, exports và log không phải source; không commit dữ liệu nhân sự.

App phục vụ localhost, chưa có đăng nhập/phân quyền nhiều người dùng. Tên người duyệt và đồng thuận là khai báo; cần lớp xác thực riêng trước khi dùng như dịch vụ qua mạng.
