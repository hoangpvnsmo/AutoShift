# Kiến trúc AutoShift

## Các tầng

Một backend Python, một frontend Vue, SQLite và worker process cục bộ. Không thêm dịch vụ phân tán hoặc lõi tối ưu thứ hai.

```mermaid
flowchart TD
 UI[Vue] --> API[FastAPI và DTO]
 API --> APP[Application services]
 APP --> READ[schedule_sources / input_data / repository]
 APP --> SOLVE[CP-SAT / REPAIR / CASCADE / cân năm]
 APP --> CHECK[Independent Validator]
 READ --> DB[(SQLite)]
 API --> JOB[JobManager]
 JOB --> WORKER[Worker process]
 WORKER --> READ
 WORKER --> SOLVE
 WORKER --> CHECK
 WORKER --> SAVE[version_service]
 SAVE --> DB
 SOLVE --> DOMAIN[MonthData / effective_staff / cấu hình]
 CHECK --> DOMAIN
```

Solver dựng ràng buộc toán học; Validator đọc mã lịch và kiểm tra trực tiếp. Hai bên chia sẻ dữ liệu/cấu hình, không chia sẻ cách thực thi hard rules.

## Đầu mối mã nguồn

| Module | Trách nhiệm |
|---|---|
| `api.py`, `business_api.py`, `replan_api.py`, `overtime_api.py` | DTO, điều phối API, response/download |
| `services.py` | Yêu cầu, nhân sự, cấu hình, job tháng, xác nhận phiên bản |
| `business.py` | Vòng đời V1/V2, chốt và đổi ca; không chứa CP |
| `publications.py`, `reopening.py` | Công bố dự kiến, mở lại V1, lưu bản cũ |
| `annual.py`, `year_service.py` | Tạo/xác nhận V0 năm nguyên tử, chuẩn bị cân năm |
| `replan.py`, `replan_objectives.py` | Biến động dài hạn, review và áp dụng revision, tái sử dụng CASCADE |
| `schedule_sources.py` | Chọn nguồn V0/V1/V2, REPAIR, biên, ledger; đọc phiên bản theo lô |
| `input_data.py` | Tổng hợp dữ liệu hiệu lực từ nguồn chính thức; không gọi application service |
| `repository.py` | Snapshot bất biến và kết quả kiểm tra đã lưu; không quyết định lifecycle |
| `version_service.py` | Phiên bản/cells/validation/score/change records và draft nghiệp vụ |
| `input_dependencies.py` | Hiệu lực kết quả theo phụ thuộc, tách khỏi CAS ghi đồng thời |
| `provenance.py` | Hash source/runtime có cache, trả bản sao cho caller |
| `jobs.py`, các `*_worker.py` | Sở hữu tiến trình, cancellation/recovery, chạy và lưu candidate |
| `repair*.py`, `cascade*.py`, `year_balance*.py`, `year_metrics.py` | Sửa ổn định, cân bằng, metric độc lập với biến CP |
| `core/` | Dữ liệu/cấu hình, hard builders, objective, checkpoint, LNS/ALNS, Excel |
| `validator/` | Catalog, cấu hình, kiểm tra trực tiếp, score và CLI |
| `models.py`, `db.py`, `db_guards.py`, `migration_service.py` | ORM, engine/CAS/backup, trigger, nâng cấp có kiểm chứng |
| `reporting.py`, `downloads.py` | Export lưu lâu và file tải HTTP tạm |

`serialization.py` chuyển ORM sang JSON để tầng dữ liệu không phải import `services`. Exception điều khiển worker nằm trong domain. Hàm kiểm tra REPLAN dùng chung nằm ngoài worker để API review không import ngược entrypoint.

Đồ thị import gồm cả import trong hàm/dynamic import, tạo bằng `scripts/audit_project.py`; ba cụm vòng trước refactor đã được loại bỏ. Test kiến trúc chặn vòng mới và repository/input loader gọi ngược service. Alias import còn lại chỉ có một định nghĩa.

## Chuỗi tính toán và transaction

1. API kiểm tra DTO và CAS hiện tại.
2. Service chọn nguồn lịch, tổng hợp input hiệu lực/biên, kiểm tra rồi chụp snapshot/dependencies.
3. Worker giải từ snapshot, không giữ transaction trong thời gian Solver chạy.
4. Validator kiểm tra candidate, phạm vi, khóa, biên và chất lượng.
5. Trước ghi: lấy write reservation, kiểm tra cancellation, dependencies và con trỏ. Lưu cả candidate hoặc rollback.
6. Xác nhận/chốt là transaction riêng, kiểm tra lại. Gói năm/liên kết xác nhận nguyên tử.

`FEASIBLE` là có nghiệm. `OPTIMAL` chỉ chứng minh cho tầng/phạm vi đã giải. `UNKNOWN`, timeout hoặc một vùng LNS vô nghiệm không phải chứng minh toàn hệ thống vô nghiệm. Không tự nâng proof khi hủy/hết ngân sách.

## Nguồn hiện tại và lịch sử

`input_state.revision` bảo vệ ghi đồng thời. Fingerprint chứa hash đúng tháng, khóa, con trỏ, biên, ledger năm khi cần và source/runtime. Thay đổi khác năm không tự loại kết quả tháng. Snapshot/job cũ thiếu bằng chứng dependency giữ cách kiểm tra bảo thủ.

Phiên bản lịch sử lấy nhân sự, nguyện vọng và cấu hình từ snapshot; yêu cầu hiện hành có thể hiển thị overlay riêng. `/inputs` phục vụ màn hình sửa dữ liệu hiện tại. V2 kiểm tra quyền hỗ trợ ADMIN và biên vận hành hiện tại, giữ kết quả snapshot đã lưu riêng. Tái tính Validator trên snapshot không được ghi đè kết quả lịch sử.

## Frontend

App giữ điều phối lịch/tháng/phiên bản và Solver. Các trang Nhân sự, Quy tắc, Yêu cầu, Lịch sử, Thêm giờ và REPLAN sở hữu load/save riêng; trang phụ tải theo nhu cầu. Một RequestEditor phục vụ cả lịch và trang yêu cầu. ScheduleGrid dùng dữ liệu hiệu lực ngày cho quyền/phụ trách, không biến chỉ tiêu chưa tải thành số 0.

Chỉ đăng ký component Element Plus dùng thật; bảng/tab thuộc chunk Yêu cầu. Giữ locale/CSS. Generation guard loại response cũ; busy còn bật khi còn thao tác liên quan.

## Nguyên tắc bảo trì

- GET/helper đọc không tự tạo lifecycle hoặc bump revision.
- Mỗi nghiệp vụ nhiều bước có một transaction, rollback cả con trỏ, cells, audit và revision.
- Không thêm framework hoặc generic repository chỉ để chuyển tiếp tham số.
- Không xóa entrypoint vì thiếu import trực tiếp; xem cả CLI, subprocess, route và dynamic import.
- Không kế thừa proof mù sau thay đổi mô hình. Xem [MODULE_INVENTORY](refactor/MODULE_INVENTORY.md) và [Rules](RULES_AND_OBJECTIVES.md).
