# Audit trước refactor

Baseline: commit `fe83cce`, ngày 02/12/2026. Rà soát source được Git quản lý, không coi artifact, venv hoặc node_modules là mã sản phẩm. Bản sao SQLite được tạo bằng online backup, bao gồm WAL; không chạy thử trên CSDL thật.

## Phạm vi và bằng chứng

- 178 module Python; Vue/TypeScript, CLI, scripts, migrations và toàn bộ catalogue Validator đều được kiểm kê.
- SQLite khảo sát có 37 bảng ngoài Alembic: 36 bảng ORM hiện hành và `v1_amendments` tồn dư lịch sử (0 dòng, không còn đường ghi hiện hành); giữ nguyên khi nâng cấp. `integrity_check=ok`, `foreign_key_check` không có lỗi trên bản sao.
- 3 thành phần liên thông mạnh trong đồ thị import, kể cả import trong hàm/dynamic import. Đây là phụ thuộc vòng cần xử lý, không đồng nghĩa cả ba đều gây lỗi khởi động.
- 0 trường hợp `business_schedules.v0_id` khác `planning_months.baseline_version_id` trong dữ liệu khảo sát.
- Có 13 tháng mà `current_version_id` khác `v1_id`. Hai trường này hiện có **vai trò khác nhau**: lịch đã áp dụng/nguồn tương thích và bản V1 mới nhất. Không được gộp chúng chỉ vì cùng trỏ vào schedule_versions.

Danh mục từng module, hàm, phụ thuộc, model và route nằm trong [MODULE_INVENTORY.md](MODULE_INVENTORY.md). JSON bằng chứng và số đo ở `artifacts/refactor/inventory-before.json`, `api-before.json`, `solver-before.json`.

## Trách nhiệm và luồng hiện tại

| Nhóm | Đầu vào → đầu ra | Dữ liệu đọc/ghi | Nơi sử dụng |
|---|---|---|---|
| `api`, `business_api`, `replan_api`, `overtime_api` | HTTP/schema → JSON, Excel, SSE | Gọi service; một số route đang tự điều phối nghiệp vụ | Vue và API nội bộ |
| `services` | DTO + revision → thao tác tháng/nhân sự/đăng ký/solver | Nhiều bảng đầu vào, phiên bản, job | API, scripts, integration tests |
| `repository` | month/version ID → MonthData, snapshot, version | Nhân sự, quyền, rules, demand, history, assignments | Hầu hết application service/worker |
| `business`, `publications`, `reopening` | lifecycle, đề xuất đổi ca → V1/V2, kiểm tra | business_schedules, publication, recovery, operation, audit | Lịch trực, công bố/chốt/mở lại |
| `annual`, `year_*`, `repair_balance_context` | kế hoạch, nguồn V1/V0 → thống kê/cân bằng | annual plan/revision, inputs, versions | Kế hoạch năm và REPAIR |
| `admin_support`, `overtime` | cấu hình/nhiệm vụ → dữ liệu hiệu lực và báo cáo | Default/exception, phút, lịch sử xác nhận | Nhân sự, Thêm giờ, inputs, Solver |
| `worker`, `cascade_worker`, `replan_worker` | job đã chụp đầu vào → kết quả nháp | solver_runs, snapshots, versions | Tiến trình Python riêng |
| `core` | MonthData → nghiệm CP-SAT/LNS/ALNS | Excel/JSON đầu vào, checkpoint riêng | CLI, worker |
| `validator` | mã lịch + chính sách → finding, vector | Kiểm tra trực tiếp; không dùng kết quả CP để kết luận hợp lệ | Mọi chế độ, đổi ca, xuất Excel |
| Vue | API → lịch và thao tác | Backend quyết định tính hợp lệ | Lịch, đăng ký, nhân sự, rules, năm, lịch sử, thêm giờ |

## Vấn đề đã xác nhận

1. **Repository phụ thuộc ngược nghiệp vụ.** Loader gọi business/admin_support/overtime; save_version tự gọi draft_saved. Các module này lại gọi repository hoặc services. Cần tách nguồn đọc thuần khỏi điều phối tạo phiên bản, không thêm generic repository/framework.
2. **Con trỏ V0 bị lưu hai nơi.** Dữ liệu hiện khớp nhưng không có ràng buộc ngăn sai lệch. Baseline tháng là nguồn chính thức; thông tin V0 trả về API có thể dẫn xuất từ đó. `current_version_id` không phải bản sao V1 và cần giữ ý nghĩa áp dụng/tương thích.
3. **GET có thể ghi lifecycle.** Các route xem business/year và preview dùng lifecycle tạo bản ghi. Việc xem dữ liệu không được tạo trạng thái nghiệp vụ.
4. **Revision đang kiêm quá nhiều trách nhiệm.** Cùng một counter vừa khóa ghi đồng thời, vừa vô hiệu hóa lịch/job mọi tháng. Cần giữ CAS toàn workspace nhưng kiểm tra độ mới của kết quả bằng fingerprint đầu vào/phụ thuộc thật.
5. **Lịch sử và hiện trạng bị trộn khi xem.** `Service.calendar` luôn nạp/validate input hiện tại trước khi đọc snapshot được chọn. Một input hiện tại lỗi có thể cản việc xem phiên bản cũ vốn hợp lệ. Cần hiển thị rõ snapshot lịch sử và kiểm tra theo chính sách hiện tại.
6. **Nhiều lượt đọc và tính năm trên trang tháng.** Số đo baseline có 98 truy vấn cho business calendar, 328 cho tổng hợp business năm và 156 cho quyền ADMIN. Cần batch dữ liệu, dùng session chung và chỉ tải tổng hợp năm khi thực sự cần.
7. **Hash source lặp.** Mỗi snapshot đọc và hash lại cả source/runtime. Có thể dùng provenance theo process/phát hành, với điều kiện invalidation rõ và không kế thừa chứng minh khi code thay đổi.
8. **Trạng thái nhân sự theo ngày chưa dùng nhất quán.** `employee_on` và quyền hỗ trợ ADMIN đã có nhưng một số bộ đếm năm dùng group/quyền tĩnh. Cần đối chiếu bằng lịch nhỏ tính tay và biểu thức CP; chỉ sửa các sai khác được chứng minh là lỗi đếm.
9. **App.vue ôm nhiều màn hình và trạng thái.** Cần tách theo nghiệp vụ và tái sử dụng editor/bảng lịch; không tạo lớp state trung gian không cần thiết. Bundle baseline JS 1.187.202 byte, CSS 392.695 byte.
10. **Bàn giao Windows thiếu quy định line ending.** Source guard hash byte thô; checkout với autocrlf làm khác 61 file, checkout LF lại còn một file được manifest ghi CRLF. Đây là lỗi tái lập phát hành; cần chuẩn hóa LF cho source và cập nhật manifest kiểm chứng.
11. **Tài liệu đầu trang và phần 4.8/5.0 mâu thuẫn.** README còn nói thiếu Validator/REPAIR/GUI dù các chức năng này đã có. Cần một hướng dẫn vận hành hiện hành và ghi rõ tài liệu cũ là lịch sử.
12. **Chưa có lệnh QA tổng hợp.** Test backend, frontend, E2E, migration, integrity và benchmark đang rời rạc. Cần một script chạy tuần tự, lưu kết quả thực và trả exit code đúng.

## Dữ liệu giống nhau có chủ đích

- Snapshot đầy đủ, lịch từng phiên bản, publication, recovery V2 và manifest revision năm phục vụ hậu kiểm; không xóa để tiết kiệm vài dòng.
- V2 là trạng thái vận hành có thể thay đổi, V1 là lịch chính thức. Hai lưới này không có cùng trách nhiệm.
- Báo cáo Validator/objective lưu kèm run là bằng chứng của lần kiểm tra, không phải nguồn thống kê hiện hành.
- Cấu hình trong snapshot là đầu vào đã tổng hợp; cấu hình hiện hành phải đến từ các bảng/rule profile chính thức.

## Điểm chưa được phép diễn giải lại nghiệp vụ

- REPAIR có bước cân bằng cho phép thêm 0–2 ô. Một test CASCADE cũ kỳ vọng đúng 2 ô ở tháng sau từng nhận 4 ô ở bản gốc; lượt baseline toàn bộ hiện tại lại qua. Giữ objective/quota; báo tính không tất định và so sánh vector/giới hạn thay vì âm thầm đổi nghiệp vụ hay nới assertion.
- ADMIN không đi ca 1/ĐĐPT/cuối tuần theo quy định hiện hành; quyền hỗ trợ không tự cấp các quyền này.
- `active_from/active_until` ở employee master chưa phải toàn bộ nguồn quyết định trạng thái tháng. Không tự diễn giải lại chúng để sửa lịch cũ; timeline được snapshot bảo toàn vẫn cần được tôn trọng.
- Chính sách công vượt cơ bản tách khỏi công quy đổi. Không cộng thêm giờ vào giới hạn công vượt khi chưa có quy định mới.

## Code cũ và API tương thích

Chưa kết luận module nào là dead code chỉ từ import trực tiếp. `core/legacy` còn được dùng đối chứng; các CLI run_stage3/run_step47 và manifest lịch sử phục vụ kiểm thử/tương thích checkpoint. Các API kỹ thuật được Vue, scripts và test dùng để xem/khôi phục phiên bản. Chỉ loại bỏ cơ chế trùng trách nhiệm sau khi có đường thay thế duy nhất và kiểm tra các caller, route, subprocess, script, dynamic import.
