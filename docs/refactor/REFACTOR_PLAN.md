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
