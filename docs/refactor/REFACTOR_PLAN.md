# Kế hoạch refactor

Thực hiện trong worktree riêng từ `fe83cce`; ứng dụng và CSDL thật giữ nguyên đến khi nâng cấp đã kiểm chứng. Mỗi nhóm thay đổi được commit riêng. Không thay đổi CP-SAT/LNS/ALNS, hard rules, thứ tự objective hoặc quota REPAIR.

| Giai đoạn | Thay đổi cụ thể | Kiểm chứng bắt buộc |
|---|---|---|
| 0. Audit/baseline | Danh mục module/API/schema, backup, toàn bộ test, đo query/API/solver/bundle | Lưu raw kết quả trước khi sửa hành vi |
| 1. Nguồn lịch/CSDL | Một nguồn V0, nguồn V1/V2/repair/biên/năm tập trung; GET thuần đọc; index cần thiết; migration bảo toàn dữ liệu | DB mới và copy cũ, rollback, FK/integrity, mọi phiên bản/cell/audit giữ nguyên |
| 2. Phụ thuộc và input | Bỏ repository → service; chuyển điều phối lưu phiên bản sang application; loader chỉ gọi nguồn đọc; serializer dùng chung; provenance tái lập | Cycle graph, import/CLI/subprocess, snapshot và workflow regression |
| 3. Độ mới đầu vào | CAS cho ghi đồng thời; fingerprint cho input/phụ thuộc tháng/năm/biên, không dùng global revision như mọi loại invalidation | Thay đổi liên quan bị chặn, thay đổi không liên quan không vô hiệu hóa; cùng lúc ghi/confirm vẫn an toàn |
| 4. Quy tắc/đếm công | Trạng thái nhân sự theo ngày và dữ liệu hiệu lực dùng chung; sửa sai khác đếm được chứng minh; dùng chung định nghĩa phút/công | Lịch tính tay, CP vs Validator, chuyển nhóm/ngoại lệ qua tháng/năm, vector không đổi ngoài lỗi đã chứng minh |
| 5. API/hiệu năng | Batch lookup, session chung, bỏ tính năm không cần khi xem tháng; tách snapshot lịch sử/kiểm tra hiện trạng; quản lý artifact xuất | Query count/median trên cùng copy, GET không ghi, export lịch sử, không mất dữ liệu do cleanup |
| 6. Vue | Tách màn hình theo nghiệp vụ, editor dùng lại, kiểu dữ liệu rõ, chỉ đăng ký UI component dùng thật | Vitest, typecheck, production build, E2E, console/network và stale/loading |
| 7. QA/triển khai | Một runner backend/frontend/E2E/DB/benchmark, clean checkout/install, fault/recovery cases | Chạy thật, PASS/FAIL/BLOCKED có bằng chứng và lệnh tái lập |
| 8. Tài liệu/bàn giao | README, kiến trúc, ERD/nguồn dữ liệu, workflow Mermaid, rules/objectives, test matrix, final report | Liên kết source/test chính xác, công bố mọi giới hạn |

## Quyết định giới hạn phạm vi

- Không bỏ snapshot hoặc lịch các phiên bản; dung lượng hiện tại nhỏ, giá trị hậu kiểm lớn.
- Giữ SQLite và worker process. Không thêm dịch vụ, generic repository, event bus, framework hoặc một bộ tối ưu mới.
- Loại bỏ con trỏ V0 trùng chỉ sau khi migration xác nhận mọi giá trị khớp. `current_version_id` tiếp tục là nguồn áp dụng/tương thích, không gộp với draft V1.
- Những dữ liệu cũ chưa có bằng chứng dependency đầy đủ được xử lý bảo thủ và ghi rõ, không tự khẳng định còn hợp lệ.
- Lỗi nghiệp vụ chưa có cách diễn giải duy nhất được ghi lại và giữ hành vi; tiếp tục các phần độc lập. Không đánh dấu PASS cho kịch bản chưa chạy.

## Giai đoạn 1 đã kiểm chứng

Migration 0009 bỏ duy nhất cột dẫn xuất `business_schedules.v0_id` sau khi xác nhận bằng con trỏ baseline của tháng. Thuộc tính/API `v0_id` vẫn có, đọc trực tiếp từ tháng; không còn bộ ghi riêng. Các FK theo tháng và ngoại lệ ADMIN mâu thuẫn được kiểm tra thêm ở SQLite. DDL các migration cũ được đóng băng để không phụ thuộc ORM mới. Migration dùng transaction DDL, tạm tắt FK trên riêng connection bảo trì khi rebuild và kiểm tra lại trước commit.

Đã chạy: 6/6 test dữ liệu/migration mới, 52/52 regression vòng đời/đổi ca/công bố/mở lại/REPLAN/Clear/clean-release. Nâng bản sao CSDL có dữ liệu: 37 bảng cũ giữ nguyên mọi dòng/cột không dẫn xuất, integrity OK và không lỗi FK. Chưa áp dụng vào CSDL thật ở giai đoạn này.

## Giai đoạn 2 đã kiểm chứng

`input_data` chỉ tổng hợp nguồn đọc; `repository` lưu snapshot; `version_service` điều phối tạo phiên bản/lifecycle; `serialization` dùng chung cho API; `schedule_sources` chọn nguồn lịch; `provenance` tránh hash lại khi dấu vết file không đổi. Worker không còn phải import ngược worker entrypoint chỉ để dùng exception; validation REPLAN dùng chung không phụ thuộc worker.

Đồ thị import, kể cả import trong hàm/dynamic import: từ 3 SCC về 0. Đã chạy 47/47 regression dữ liệu, ADMIN, thêm giờ và REPLAN, cùng 2/2 test kiến trúc/cache invalidation. Các test cũ chỉ đổi đường import khi hàm chuyển đúng tầng; không nới assertion hoặc đổi kỳ vọng nghiệp vụ.

## Giai đoạn 3: phạm vi hiệu lực đầu vào

Giữ `input_state.revision` làm CAS cho biểu mẫu/ghi đồng thời. Snapshot và SolverRun mới mang `input_dependencies` gồm hash dữ liệu tháng, khóa, con trỏ đã áp dụng, nguồn biên, ledger năm khi mục tiêu cần và chữ ký mã nguồn/runtime. Không thêm cột revision hoặc lưu thống kê dẫn xuất. Các job/snapshot cũ thiếu dấu vết được kiểm tra bảo thủ theo revision cũ.

Ngoại lệ có chủ đích: tháng láng giềng mới xuất hiện sau khi chạy chưa từng là đầu vào; trước lưu/duyệt phải kiểm tra biên hiện tại trong transaction ghi. Tháng láng giềng đã tồn tại mà thay đổi vẫn làm kết quả cũ hết hiệu lực. V2 xa phạm vi không tham gia ledger công bằng năm. Mọi thành viên của gói năm/liên kết được kiểm tra trước khi đổi con trỏ.

Kiểm thử REPLAN cũ chỉ tăng bộ đếm được cập nhật phần thiết lập để thay đổi ngày lễ của kế hoạch thật rồi tăng revision; giữ nguyên toàn bộ assertion từ chối và không tạo revision chính thức. Kiểm thử mới riêng xác nhận thay đổi khác năm được phép và stale CAS vẫn bị chặn. Đây là thay đổi mô hình hiệu lực được yêu cầu, không nới điều kiện nghiệm hoặc assertion.

## Giai đoạn 4: trạng thái theo ngày và biên vật lý

Quyền quan hệ có hiệu lực một phần tháng được loader tổng hợp thành `dated_shift_permissions` trong input/snapshot, không lưu thành cấu hình độc lập ở RuleProfile. `employee_on` áp quyền này rồi áp `staff_changes` đúng thứ tự ưu tiên sẵn có; trả cả trạng thái hoạt động và quyền hỗ trợ. Quyền mặc định ADMIN chưa khai báo vẫn là `true`. Bộ mã công cơ bản có một định nghĩa dùng chung; bảng `work_codes` là danh mục FK đối chiếu, JSON snapshot giữ cấu hình lịch sử.

Bộ đếm và biểu thức CP cân năm tính ca SHIFT/ADMIN theo ngày hiệu lực. Mức phơi nhiễm tính theo ngày tham gia và công chuẩn, không so người trực một phần năm bằng số ca thô. Giữ nguyên công cơ bản, công chuẩn, công vượt tháng và spread theo nhóm định danh tháng của Stage 3: cách chia quota tháng khi đổi nhóm giữa tháng chưa có quy định riêng nên không tự chia tỷ lệ. Các tầng objective, thuật toán Exchange/CP/LNS/ALNS và quota REPAIR không thay đổi.

Cân năm bảo vệ V1 đã chốt ngay cả khi thêm giờ tắt. V1 là ledger bất biến; chỉ đuôi hard rules lấy V2, ngày thứ sáu cho cửa sổ chất lượng vẫn lấy V1. Linked CP và Validator thực hiện độc lập việc này. Các tháng đã chốt không bị kiểm tra lại bằng input đang sửa để rồi tự động thay lịch cũ.

## Giai đoạn 5: nguồn đọc và truy vấn

`version_frames` tải phiên bản/snapshot và ô lịch theo lô; báo cáo công năm dùng một policy, một tập nhiệm vụ xác nhận và một lần tải lịch. Cảnh báo ADMIN vẫn đọc đầy đủ V0/V1/V2 nhưng nạp quyền một lần. API lịch tháng không tính lại cả năm mặc định; `include_year=true` là yêu cầu rõ ràng, có cờ `year_metrics_loaded`, không điền số 0 cho dữ liệu chưa tải.

Lịch sử đọc nhân sự, nguyện vọng và cấu hình từ snapshot, vẫn cho phép overlay yêu cầu hiện hành được gắn nhãn riêng. `/months/{id}/inputs` cung cấp dữ liệu hiện tại cho màn hình cấu hình/nhân sự; lịch cũ vẫn xem/xuất được khi input mới đang sai. Kiểm tra V2 dùng quyền hỗ trợ ADMIN và biên vận hành hiện tại; V0/V1 lịch sử không bị nạp đè. API trả phạm vi validation rõ ràng và giữ kết quả kiểm tra snapshot đã lưu.

File tải HTTP đặt ở thư mục tạm riêng, xóa sau khi gửi xong. File sót do tiến trình ngắt được dọn sau 24 giờ trong đúng thư mục này; không dọn bản sao CSDL, lịch sử hoặc file xuất CLI. Đã chạy 4/4 kiểm thử mới và 73/73 hồi quy liên quan; số truy vấn báo cáo công năm không tăng theo số tháng trong kiểm thử 1 → 12 tháng.

## Giai đoạn 6: màn hình và tải mã giao diện

Tách Nhân sự, Quy tắc, Yêu cầu/nguyện vọng và Lịch sử thành component có trạng thái/load/save riêng; App giữ điều phối lịch, Solver và các luồng chung. Một RequestEditor dùng cho cả lịch và trang yêu cầu. Các trang nhập lấy nguồn `/inputs`; xem phiên bản lấy snapshot. ScheduleGrid dùng dữ liệu hiệu lực theo ngày cho quyền ca/phụ trách, và hiển thị `—` cho chỉ tiêu chưa tải. Thống kê năm chỉ được nạp khi mở chi tiết, không xóa các ô V2 đang sửa.

Chỉ đăng ký các component Element Plus thực sự dùng. Các trang phụ tải bất đồng bộ, bảng/tab chỉ thuộc chunk Yêu cầu; giữ nguyên locale tiếng Việt và CSS hiện hành. Typecheck, 22/22 Vitest và production build đã chạy thành công. Bản build hiện tại có entry khoảng 477 KB (trước 1.187 KB); tổng bundle và E2E sẽ được đo/ghi nhận cuối cùng, không suy từ kích thước entry ra tốc độ sử dụng thực tế.

## Giai đoạn 7–8 đã thực hiện

Backend cuối 579/579, frontend 22/22, typecheck/build, 5 luồng browser thật và cài từ checkout/venv/npm sạch đã chạy. Có kiểm tra worker bị kill, khởi động lại, DB locked, rollback và công cụ kiểm digest/grid/JSON refs ngoài SQLite FK. Runner tổng hợp không đụng DB thật/cổng 8765. Test fixture stale/Clear/CASCADE đã được công khai trong TEST_MATRIX, giữ nguyên nghiệp vụ và thêm test mặc định CASCADE thay cho giả định số ô không đúng với bước cân bằng tùy chọn.

Benchmark CP 9 case có mô hình/vector giống nhau; benchmark workflow/API/bundle và mọi giới hạn nằm trong FINAL_REPORT. Không tối ưu core CP hoặc nới hard để cải thiện thời gian. Nạp thống kê tháng chỉ đọc tháng láng giềng và vẫn hợp nhất lịch sử import cho cuối tuần đầu tháng.

README, ARCHITECTURE, DATABASE, BUSINESS_WORKFLOW, RULES_AND_OBJECTIVES, TEST_MATRIX và FINAL_REPORT là bộ bàn giao hiện hành. `document_reference.py` sinh phụ lục schema/module/rule/API/test; khi không cung cấp log test sẽ ghi NOT_RUN thay vì tự đánh PASS. Các log và CSDL thử giữ ở artifacts, không đưa dữ liệu nhân sự lên Git.
