# Báo cáo refactor AutoShift

Ngày nghiệm thu: 02/12/2026. Đối chứng ban đầu: `fe83cce`. Thực hiện trong worktree riêng, dùng online backup để thử migration/benchmark; không thử Solver trên CSDL đang vận hành. Các commit được chia theo nguồn dữ liệu, dependency, quyền theo ngày, truy vấn, frontend và QA.

## Kết quả chính

Giữ kiến trúc Python/FastAPI/SQLite, Vue/TypeScript, CP-SAT, Exchange, LNS/ALNS và Independent Validator. Không thay thứ tự hard/soft/objective hoặc quota REPAIR. Đã thống nhất nguồn V0, bỏ import vòng, tách hiệu lực đầu vào khỏi CAS, sửa quyền ca theo ngày, tách lịch sử khỏi input hiện hành và giảm truy vấn/tải JavaScript. Hồ sơ V0/V1/V2, snapshot, publications/reopens, swap và revision năm được bảo toàn.

| Hạng mục | Trước | Sau | Diễn giải |
|---|---:|---:|---|
| Backend/Solver/Validator | 547 PASS | 579 PASS | Không fail/error/skip trong lượt cuối; thêm 32 test |
| Frontend | 20 PASS | 22 PASS | Typecheck và build đều qua |
| Import SCC | 3 | 0 | AST gồm import trong hàm và dynamic import có tên tĩnh |
| Python module khảo sát | 178 | 202 | Có thêm test, QA/migration và module trách nhiệm cụ thể |
| Tổng JS production | 1.187.202 byte | 617.919 byte | Giảm 47,95%; entry 477.433 byte, phần còn lại tải theo màn hình |
| Tổng CSS | 392.695 byte | 392.699 byte | Giữ style thư viện/giao diện, gần như không đổi |
| Python nghiệp vụ không rỗng | 10.803 dòng / 114 file | 11.273 dòng / 124 file | Chỉ `autoshift5`, `core`, `validator`; không coi giảm LOC là mục tiêu |
| DB bản sao | 25.714.688 byte | 25.714.688 byte | Không VACUUM/xóa lịch sử để tạo thành tích dung lượng |

Số đo bundle là tổng file `.js`/`.css` trong production assets, không nhầm entry với tổng tải cả ứng dụng. Chưa đo RAM/CPU hệ thống, tốc độ qua mạng hoặc trải nghiệm trên nhiều thiết bị; không suy các giá trị này từ query count hay kích thước bundle.

## Vấn đề, nguyên nhân và thay đổi

| Vấn đề phát hiện | Nguyên nhân | Sửa và file chính |
|---|---|---|
| V0 có hai con trỏ cùng nghĩa | `baseline_version_id` và `business_schedules.v0_id` cùng phải được cập nhật | `schedule_sources.py`, `models.py`, migration `0009`: một cột chính thức, API `v0_id` đọc dẫn xuất |
| Không thể gộp current với V1 | 13 tháng có giá trị khác nhau nhưng khác ý nghĩa hợp lệ | Giữ `current_version_id` cho lịch đã áp dụng kỹ thuật, `v1_id` cho lifecycle; ghi rõ nguồn |
| GET tạo trạng thái | Hàm đọc gọi hàm tạo lifecycle | Đọc nguồn thuần qua `schedule_sources`, chỉ action ghi mới tạo lifecycle; test revision/row count |
| Revision toàn cục làm stale quá rộng | CAS và hiệu lực nghiệp vụ dùng chung một số | `input_dependencies.py`: hash tháng/biên/ledger/source thực sự phụ thuộc; giữ CAS cho ghi; kiểm cả gói trước mutate |
| Repository gọi service và 3 chu trình import | Loader/serializer/save workflow đặt chung với truy vấn và worker exception | Tách `input_data`, `serialization`, `version_service`, `db_guards`; REPLAN/worker chia theo trách nhiệm thực tế |
| Quyền quan hệ một phần tháng bị từ chối/diễn giải khác | Loader chỉ hợp quyền cho cả tháng; override và consumer dùng nguồn khác | `core/data/effective_staff.py`, loader/eligibility/config, Validator/CP/report dùng resolver theo ngày |
| Sửa quyền cả tháng còn sót grant | Chỉ sửa một bản ghi trong nhiều khoảng giao tháng | `services.py`: thay phần giao tháng, giữ phần ngoài tháng, hợp segment không trùng start key |
| Người đổi nhóm giữa tháng bị đếm sai ca năm | Dùng nhóm của bản ghi tháng cho mọi ngày | `year_metrics`, `linked_model`, repair context: đếm SHIFT/ADMIN theo ngày và exposure |
| Cân năm có thể lấy sai nguồn biên/ledger | Trộn lịch tối ưu năm với lịch vận hành | Giữ V1 chốt bất biến cho ledger; overlay đúng 5 ngày V2 cho hard boundary; giữ ngày thứ sáu V1 cho chất lượng |
| Xem lịch cũ bị ảnh hưởng input đang sửa | Nạp/validate cấu hình hiện hành khi xem snapshot | Historical frame/calendar/export đọc snapshot, current requests overlay được gắn nhãn; `/inputs` riêng cho trang quản lý |
| Truy vấn năm lặp theo tháng | Tải version, snapshot, assignments, policy/manual từng lượt | `version_frames` batch, một policy/tập manual, context dùng chung; tháng chỉ đọc láng giềng khi cần |
| Cuối tuần đầu tháng báo thiếu biên import | Context rỗng thay thế luôn Previous | Hợp nhất Previous + context + lịch; test tính tay khi chưa có planning tháng trước |
| Hash lại source nhiều lần | Quét mã ở mỗi snapshot/job | `provenance`: cache theo dấu vết file, invalidation khi đổi file; kiểm chứng không kế thừa proof sai |
| Export HTTP tích lũy | Không quản lý vòng đời file tạm | `downloads`: thư mục riêng, xóa sau send; dọn file sót >24h đúng thư mục này |
| App.vue và bundle lớn | Quản lý nhiều form/trang và đăng ký toàn bộ UI library | Trang Nhân sự/Rules/Requests/History tự quản lý state; RequestEditor dùng lại; lazy 6 màn hình; component Element Plus dùng thật |
| Loading chồng nhau làm sai trạng thái | Lượt load cũ tắt busy khi lượt mới chưa xong | BusinessSchedule dùng đếm pending action; E2E xác nhận editor không bị mất |
| Ô trọng số phủ nút lưu | CSS áp lên mọi input hậu duệ Element Plus | Thu selector về input trực tiếp; browser quản lý nguyện vọng chạy thành công |
| Migration cũ phụ thuộc ORM mới | Alembic dùng metadata hiện hành cho schema lịch sử | Đóng băng DDL 0001–0008, common upgrade có backup/kiểm rows, transaction DDL và FK check |

Không thêm generic repository, factory, framework, cache thống kê, Redis hay PostgreSQL. Những điểm lặp đã loại: con trỏ V0, loader trong service/repository, serializer API, nơi điều phối save version, định nghĩa mã công cơ bản, worker exception và logic nguồn lịch. Các phần lặp có chủ đích vẫn giữ: snapshot lịch sử, V2 có thể sửa cùng swap log, objective/proof/validation của lần chạy, roster/cấu hình từng tháng.

## CSDL và bảo toàn dữ liệu

Schema 0009 bỏ duy nhất `business_schedules.v0_id` sau kiểm tra khớp baseline; không thêm bảng nghiệp vụ. Hiện có 36 bảng ORM + Alembic. DB cũ còn `v1_amendments` tồn dư, được giữ nguyên: tổng 38 bảng vật lý trên bản sao, DB mới 37. Không xóa bảng lịch sử chỉ vì không còn đường ghi.

Migration đóng băng DDL cũ, backup online có WAL, từ chối job đang hoạt động, kiểm toàn bộ các dòng/cột cũ chung bằng digest/count; chỉ cho phép bỏ cột dẫn xuất đã nêu. FK tạm tắt trên riêng connection bảo trì trước transaction rebuild, kiểm lại trước commit; mọi app connection bật FK. Có test từ chối V0 bất đồng và giữ schema/backup. Phục hồi bằng backup và source tương ứng; không dùng destructive downgrade.

Bản sao dữ liệu vận hành sau nâng cấp: **273 snapshot, 113 version, 72.345 assignment cells**, 13 tháng, 2 annual plan; giữ các operational cells, swap, publication, reopen và overtime history. SQLite integrity `ok`, 0 FK lỗi; công cụ kiểm bổ sung xác nhận snapshot digest/full grid/JSON version refs/con trỏ cùng tháng. Fault smoke cố ý thêm digest/ref sai được phát hiện. Không lưu thêm thống kê có thể tính lại.

## Đối chứng Solver và chất lượng

Đo cùng input, seed 2027, 1 worker, giới hạn CP 3 giây, 3 lần/case. `benchmark_refactor.py` đo hard model và workforce objective, sau đó chấm **đầy đủ vector 9 tầng bằng bộ kiểm tra độc lập**. Phép đo này không tuyên bố đã tối ưu toàn cục mọi tầng E01–E06. Full workflow được chạy riêng bên dưới.

| Case | Status cả 3 lượt ở hai phía | Median trước (s) | Median sau (s) |
|---|---|---:|---:|
| Demo | FEASIBLE | 3,088 | 3,100 |
| Nhiều đăng ký (75% cells cố định) | OPTIMAL | 0,128 | 0,122 |
| Thiếu nhân sự | INFEASIBLE | 0,069 | 0,060 |
| Nhiều ngoại lệ ADMIN | OPTIMAL | 0,978 | 0,954 |
| Hoán vị ID seed 7 | FEASIBLE | 3,100 | 3,093 |
| Hoán vị ID seed 29 | FEASIBLE | 3,111 | 3,093 |
| Hoán vị ID seed 83 | FEASIBLE | 3,097 | 3,103 |
| Snapshot quy mô vận hành | FEASIBLE | 3,117 | 3,106 |
| Snapshot vận hành, cố định để chấm vector | OPTIMAL | 0,136 | 0,162 |

9 input digest khớp. Mọi objective vector khớp trước/sau trong cả 3 lượt; 48 nghiệm tìm được có **0 hard errors**, 6 lượt thiếu người trả INFEASIBLE đúng. Chạy riêng `--models-only` chứng minh SHA256 của CP proto giống nhau ở cả 9 case. Các test về thay đổi quyền theo ngày và biên V2 kiểm chứng sửa lỗi ngoài các fixture tĩnh này; không sử dụng benchmark tĩnh để phủ nhận nhu cầu sửa lỗi đó.

Full workflow 12 tháng năm nhuận, 3 lượt mỗi phía:

| Workflow | Trước | Sau | Chất lượng |
|---|---:|---:|---|
| ANNUAL + confirm 12 tháng | 4,073 s | 5,812 s | Mọi lượt SUCCEEDED, đủ 12 tháng |
| REPAIR một yêu cầu | 3,493 s | 3,668 s | Số ô thay đổi [2,2,2] ở cả hai phía |

Có chi phí thêm cho dependency capture/kiểm tra ledger và đầu vào. **Không kết luận Solver nhanh hơn.** Đây là fixture nhỏ và phép đo cục bộ; các thời gian giới hạn gần 3 giây không là bằng chứng tăng tốc thuật toán. Không sửa engine/objective để lấy số đo đẹp hơn.

## API trên cùng bản sao

5 request/API mỗi checkout, median; SQLAlchemy đếm query trong request, không gồm bootstrap. Chạy riêng sau test CPU, không đo trên DB đang thao tác. Đây là dữ liệu cục bộ, không là SLA.

| API | Query trước → sau | Median trước → sau (ms) |
|---|---:|---:|
| `/months/1/calendar` | 26 → 11 | 16,93 → 11,36 |
| `/business/months/1?kind=V0` | 98 → 24 | 111,07 → 62,00 |
| `/business/years/2027` | 328 → 12 | 520,17 → 541,73 |
| `/work-credit/2027` | 103 → 6 | 81,48 → 77,82 |
| `/admin-support?day=2027-04-01` | 156 → 10 | 136,42 → 77,61 |
| `/jobs` | 2 → 2 | 61,56 → 62,61 |

Query giảm rõ rệt ở các báo cáo nhưng API năm vẫn cần tính/chấm số liệu nên median lượt này không nhanh hơn. Không dùng phần trăm giảm query để suy ra phần trăm giảm latency. Test 1→12 tháng xác nhận query báo cáo công năm không tăng tuyến tính theo tháng. Thống kê năm trên màn hình tháng chỉ tính khi người dùng mở phần chi tiết.

## Kiểm thử và khả năng bàn giao

- **Backend cuối: 579/579**, không fail/error/skip; 561,471 giây unittest, 563,32 giây cả runner. Tất cả test cũ được chạy cùng test mới.
- Frontend 22/22, `vue-tsc --noEmit`, production build thành công. 5 luồng Chromium thật: business, REPLAN, overtime, ADMIN, management; kiểm nội dung/state/reload và DB fixture. Management ghi nhận 0 page errors/console warnings.
- Recovery: worker process bị kill thật, không partial version, restart đánh INTERRUPTED/requeue; SQLite locked trả conflict rồi retry; transaction hỏng không ghi thành công giả.
- Cài sạch: checkout Git riêng, Python venv mới, pip requirements và npm ci từ lockfile; CLI init/help, 26 backend regression quan trọng, 22 frontend/typecheck/build; browser business trên chính checkout và venv đó cùng integrity DB đã PASS. Chạy lại toàn bộ backend trên môi trường sạch cũng đạt **579/579**, 549,330 giây unittest / 554,09 giây cả runner (`clean-backend-complete.txt`).
- Lượt QA sạch cuối chạy cả **5 luồng browser** và kiểm integrity sau từng fixture: **21 PASS, 0 FAIL, 0 BLOCKED** (`qa-clean-release/results.json`). Một lượt trước chưa truyền đường dẫn Playwright bị lỗi module missing; đã cung cấp công cụ browser riêng và chạy lại đầy đủ, không tính lượt đó là PASS. README có lệnh cài/tái lập rõ ràng.
- Có runner tuần tự `scripts/verify_project.py`, công cụ `check_database.py` và benchmark độc lập. Ma trận từng chức năng/rule và từng test thực thi nằm ở [TEST_MATRIX](TEST_MATRIX.md).

Những lần lỗi trung gian được giữ log. Fixture stale/Clear/CASCADE được mô tả đầy đủ trong TEST_MATRIX: không thay hard rule/objective/quota, không xóa assertion để giấu lỗi; test CASCADE mặc định có kiểm cân bằng riêng. Lỗi CSS/loading phát hiện bằng E2E đã sửa và chạy lại thành công.

## Những giới hạn giữ nguyên hoặc công khai

1. Công cơ bản, công chuẩn, công vượt và Stage 3 nhóm theo định danh tháng giữ cách tính hiện hành. Khi chuyển SHIFT/ADMIN giữa tháng chưa có quy định chia quota tháng duy nhất; không tự chia tỷ lệ. Ledger năm/ca tham gia và quyền được xử lý theo ngày, có test riêng.
2. `Employee.active_from/active_until` là metadata hồ sơ; roster tháng và `staff_changes` mới là đầu vào tham gia hiện có. Không tự biến metadata thành hard rule mới.
3. B_WORK_TIME giữ nguyên công tắc nghiệp vụ người dùng đã yêu cầu. Khi bật mà thiếu policy thì NOT_CHECKED; nghỉ giữa các ca trực vẫn kiểm. Không tự bật lại trên DB đang dùng.
4. Snapshot/job cũ thiếu dependency manifest tiếp tục kiểm revision bảo thủ. Không sửa snapshot bất biến để giả tạo bằng chứng input mới.
5. `preferred` staffing và vài cờ ADMIN cũ chưa điều khiển mục tiêu riêng. Giữ hành vi, ghi rõ trong RULES_AND_OBJECTIVES; không tự thay nghiệp vụ.
6. Giữ worker riêng, một job hoạt động theo quy tắc hiện hành. Không thêm hàng đợi phân tán hoặc thử tải nhiều máy/người dùng.
7. App hiện phục vụ localhost, chưa có xác thực/phân quyền thực. Tên người duyệt/consent là thông tin khai báo; chưa nghiệm thu như dịch vụ công khai qua mạng.
8. Không có chứng minh tối ưu toàn cục cho mọi lần FEASIBLE/LNS/ALNS hoặc YEAR BALANCE có ngân sách. Báo cáo trạng thái đúng, không gọi timeout/UNKNOWN là INFEASIBLE.
9. File export HTTP tạm được dọn; backup, CLI exports, checkpoint, job/audit và lịch sử không bị tự xóa. Chưa thêm chính sách lưu trữ/xóa hồ sơ vì chưa có yêu cầu thời hạn nghiệp vụ.
10. Danh mục API nêu nhóm regression ở tầng dịch vụ/HTTP/browser; không coi static inventory là bằng chứng mọi route có riêng một ca E2E happy path. Test đã chạy được liệt kê rõ để người tiếp quản không hiểu quá mức phạm vi xác nhận.

## Tái lập benchmark

```powershell
python -X utf8 scripts/benchmark_api.py --root <checkout> --database <online-backup.db> --year 2027 --month-id 1 --repeats 5 --output <api.json>
python -X utf8 scripts/benchmark_refactor.py --root <checkout> --database <online-backup.db> --month-id 1 --repeats 3 --seconds 3 --output <scenarios.json>
python -X utf8 scripts/benchmark_refactor.py --root <checkout> --database <online-backup.db> --month-id 1 --models-only --output <models.json>
python -X utf8 <checkout>/scripts/benchmark_business.py --root <checkout> --output <workflow.json>
```

Chạy API/scenario bằng cùng script mới với `--root` chọn source cần đo. Full workflow dùng script của chính checkout vì đường import save workflow đã chuyển tầng. Raw artifacts: `scenarios-{before,after}.json`, `models-{before,after}.json`, `workflow-{before,after}-{0,1,2}.json`, `api-{before,after}-final.json`, `final-numbers.json`, log backend/frontend/browser/migration. Không commit DB/PII; có thể tái lập qua scripts và fixture repo.

## Triển khai bản đang dùng

Chỉ cập nhật workspace chính sau khi kiểm tra không có Solver đang chạy. Trước nâng DB thật: online backup, ghi nhận revision/policy/con trỏ/counts; migration và kiểm dữ liệu; build xong frontend rồi mới khởi động lại backend; smoke API/UI và kiểm không đổi công tắc thêm giờ/B_WORK_TIME. Không tạo lại kế hoạch 2027 hoặc xóa lịch trong lần refactor này.

<!-- DEPLOYMENT_RESULT -->

Đã áp dụng trên workspace chính `C:\AutoShift_4_8_clean`, khởi động lại tại `http://127.0.0.1:8765`. Trước dừng đã xác minh không có job hoạt động và chỉ dừng cây tiến trình do launcher sở hữu. Build frontend hoàn tất trước khởi động backend.

- DB thật nâng **0008 → 0009**, online backup: `artifacts/backups/before_migrate_dcec1e4b349f4282b3dff9ed735634c8.db`.
- So sánh **37 bảng cũ ngoài Alembic**, toàn bộ dòng/cột không dẫn xuất khớp; không bảng mới, chỉ bỏ `business_schedules.v0_id`. Sau startup tiếp tục đối chiếu mọi digest/count/con trỏ: không thay đổi.
- Revision **94** giữ nguyên. Thêm giờ vẫn **enabled=true**, 480 phút/công, ca 1/2/3 là 45/30/30 phút; mọi RuleProfile, gồm công tắc B_WORK_TIME, giữ nguyên dữ liệu.
- Integrity `ok`, 0 lỗi FK, snapshot/grid/JSON refs hợp lệ; source guard PASS. Một file có CRLF từ checkout Windows cũ đã được chuẩn hóa LF sau khi chứng minh khớp chính xác Git blob/manifest, không sửa nội dung hay sửa manifest để bỏ qua guard. Checkout sạch đã khớp ngay.
- Smoke API và Chromium bản thật PASS: hiển thị 1.302 cells, 0 page errors, 0 response lỗi. Không chạy lại lịch 2027, không sửa V0/V1/V2. Hai báo cáo Word ngoài Git của người dùng còn nguyên.
- Bằng chứng bàn giao được chép vào `artifacts/refactor/final/`; DB backup/lịch sử không đưa lên Git. Nhánh nhận mã: `feature/business-v0-v1-v2`. Cần tải lại trang đang mở để dùng bundle mới.

## Tài liệu và source thay đổi

[README](../../README.md), [ARCHITECTURE](../ARCHITECTURE.md), [DATABASE](../DATABASE.md), [BUSINESS_WORKFLOW](../BUSINESS_WORKFLOW.md), [RULES_AND_OBJECTIVES](../RULES_AND_OBJECTIVES.md), [AUDIT](AUDIT.md), [BASELINE](BASELINE.md), [REFACTOR_PLAN](REFACTOR_PLAN.md), [MODULE_INVENTORY](MODULE_INVENTORY.md) và [TEST_MATRIX](TEST_MATRIX.md) là bộ bàn giao hiện hành. Git giữ các commit theo nhóm logic; `git diff --name-status fe83cce` cho danh sách file đầy đủ.

<!-- CHANGED_FILES -->

| Git status | File |
|---|---|
| A | .gitattributes |
| M | README.md |
| M | alembic.ini |
| M | autoshift5/__main__.py |
| M | autoshift5/admin_support.py |
| M | autoshift5/annual.py |
| M | autoshift5/api.py |
| M | autoshift5/business.py |
| M | autoshift5/business_api.py |
| M | autoshift5/cascade.py |
| M | autoshift5/cascade_model.py |
| M | autoshift5/cascade_service.py |
| M | autoshift5/cascade_worker.py |
| M | autoshift5/db.py |
| A | autoshift5/db_guards.py |
| M | autoshift5/domain.py |
| A | autoshift5/downloads.py |
| M | autoshift5/importer.py |
| A | autoshift5/input_data.py |
| A | autoshift5/input_dependencies.py |
| A | autoshift5/migration_service.py |
| M | autoshift5/models.py |
| M | autoshift5/overtime.py |
| M | autoshift5/overtime_api.py |
| A | autoshift5/provenance.py |
| M | autoshift5/publications.py |
| M | autoshift5/reopening.py |
| M | autoshift5/repair_balance.py |
| M | autoshift5/repair_balance_context.py |
| M | autoshift5/replan.py |
| M | autoshift5/replan_api.py |
| M | autoshift5/replan_objectives.py |
| M | autoshift5/replan_worker.py |
| M | autoshift5/repository.py |
| A | autoshift5/schedule_sources.py |
| A | autoshift5/serialization.py |
| M | autoshift5/services.py |
| M | autoshift5/validation_policy.py |
| A | autoshift5/version_service.py |
| M | autoshift5/worker.py |
| M | autoshift5/year_balance.py |
| M | autoshift5/year_balance_cp.py |
| M | autoshift5/year_clear.py |
| M | autoshift5/year_metrics.py |
| M | autoshift5/year_service.py |
| M | core/constraints/hard_constraints.py |
| M | core/data/data_loader.py |
| M | core/data/effective_staff.py |
| A | core/data/work_codes.py |
| M | core/reporting/excel_report.py |
| M | core/validation/credit_checks.py |
| M | docs/ARCHITECTURE.md |
| A | docs/BUSINESS_WORKFLOW.md |
| A | docs/DATABASE.md |
| A | docs/RULES_AND_OBJECTIVES.md |
| A | docs/refactor/AUDIT.md |
| A | docs/refactor/BASELINE.md |
| A | docs/refactor/FINAL_REPORT.md |
| A | docs/refactor/MODULE_INVENTORY.md |
| A | docs/refactor/REFACTOR_PLAN.md |
| A | docs/refactor/TEST_MATRIX.md |
| M | frontend/src/App.vue |
| M | frontend/src/components/BusinessSchedule.vue |
| A | frontend/src/components/EmployeesPage.vue |
| A | frontend/src/components/HistoryPage.vue |
| A | frontend/src/components/RequestEditor.vue |
| A | frontend/src/components/RequestsPage.vue |
| A | frontend/src/components/RulesPage.vue |
| M | frontend/src/components/ScheduleGrid.test.ts |
| M | frontend/src/components/ScheduleGrid.vue |
| A | frontend/src/jobPresentation.ts |
| M | frontend/src/main.ts |
| M | frontend/src/style.css |
| M | frontend/src/types.ts |
| M | migrations/env.py |
| A | migrations/schema.py |
| A | migrations/schema_0001.sql |
| A | migrations/schema_0002.sql |
| A | migrations/schema_0004.sql |
| A | migrations/schema_0005.sql |
| A | migrations/schema_0006.sql |
| A | migrations/schema_0007.sql |
| A | migrations/schema_0008.sql |
| M | migrations/versions/0001_autoshift5.py |
| M | migrations/versions/0002_business_lifecycle.py |
| M | migrations/versions/0004_v1_publications.py |
| M | migrations/versions/0005_v1_reopens.py |
| M | migrations/versions/0006_annual_revisions.py |
| M | migrations/versions/0007_overtime.py |
| M | migrations/versions/0008_admin_support.py |
| A | migrations/versions/0009_schedule_sources.py |
| M | release_manifest.json |
| A | scripts/audit_project.py |
| A | scripts/benchmark_api.py |
| M | scripts/benchmark_business.py |
| A | scripts/benchmark_refactor.py |
| A | scripts/check_database.py |
| A | scripts/document_reference.py |
| M | scripts/e2e_admin_support.cjs |
| M | scripts/e2e_business.cjs |
| A | scripts/e2e_environment.cjs |
| A | scripts/e2e_management.cjs |
| M | scripts/e2e_overtime.cjs |
| M | scripts/e2e_replan.cjs |
| M | scripts/seed_admin_support_e2e.py |
| M | scripts/seed_business_e2e.py |
| M | scripts/upgrade_business.py |
| A | scripts/verify_project.py |
| M | tests/test_admin_support.py |
| M | tests/test_business_lifecycle.py |
| M | tests/test_cascade.py |
| M | tests/test_direct_swap.py |
| A | tests/test_effective_inputs.py |
| A | tests/test_input_dependencies.py |
| A | tests/test_job_recovery.py |
| M | tests/test_overtime.py |
| A | tests/test_read_views.py |
| A | tests/test_refactor_architecture.py |
| A | tests/test_refactor_database.py |
| M | tests/test_repair_reference.py |
| M | tests/test_replan.py |
| M | tests/test_v1_publications.py |
| M | tests/test_v1_reopening.py |
| M | tests/test_v50.py |
| M | tests/test_work_time_toggle.py |
| M | tests/test_year_balance.py |
| M | tests/test_year_clear.py |
| M | validator/hard_rules.py |
