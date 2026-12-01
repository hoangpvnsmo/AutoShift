# Báo cáo nâng cấp V0 / V1 / V2 — 01/12/2026

## Đối chiếu sau audit

| Hạng mục | Source trước nâng cấp | Thay đổi |
|---|---|---|
| Lập năm | ANNUAL cuốn chiếu, kiểm tra biên, Year Balance, xác nhận nguyên tử | Kế thừa engine và mục tiêu; V0 dùng làm lịch nền nghiệp vụ |
| Revisions | ScheduleVersion bất biến, mỗi lần sửa là bản con | Giữ lịch sử kỹ thuật; thêm một con trỏ V1 DRAFT hiện hành/tháng |
| Phê duyệt | Xác nhận PLANNED/PUBLISHED/ACTUAL, chưa tách ý nghĩa V1/V2 | API phê duyệt V1 ghi actor/thời gian, khóa V1, tạo V2 cùng transaction; lặp lại không ghi đè |
| Công bằng | Đếm lịch `current_version_id` | Sổ mới lấy V1 đã duyệt; Repair dùng V1 quá khứ và V0 phần còn lại |
| Biên tháng | Lấy lịch đang áp dụng | Đuôi V2 theo số ngày hard rules; dữ liệu E05 cũ hơn lấy V1 |
| Đổi ca | Sửa bản nháp rồi xác nhận bản con | V2 mutable cells + change set + preview/validate/commit; không chạy CP-SAT |
| Cạnh tranh ghi | Revision đầu vào workspace | Giữ CAS workspace, thêm revision V2, transaction cho cả lịch và audit |
| Validator | Hard rules, giờ ca, chất lượng và snapshot | Tái sử dụng; thêm API structured 9 hàng theo ngày/ca; không thêm bộ hard rules frontend |
| Dashboard | Thống kê lịch hiện hành/kế hoạch năm | Thêm V0, V1 chính thức, V0 chưa duyệt, dự báo, nhóm so sánh và min/max/TB |
| Truy cập | Localhost, origin/host checks | Giữ chế độ nội bộ, hiển thị rõ chưa có xác thực/phân quyền nhiều người dùng |

## Migration

Migration `0002`: `business_schedules`, `operational_assignments`, `swap_logs`. Không xóa hoặc cập nhật phân công, snapshot, cấu hình, phiên bản hoặc lịch sử cũ.

Đã thử trên bản sao và áp dụng sau khi sao lưu online SQLite. Đối chiếu count + SHA-256 toàn bộ row của **25 bảng cũ**, tất cả giữ nguyên (ngoại trừ bảng đánh dấu revision Alembic được kiểm tra riêng). Có **13 tháng có lịch cũ cần người quản lý rà soát ý nghĩa phê duyệt**; số lịch bị tự suy đoán thành V1 APPROVED là **0**. Không có Solver hoạt động lúc sao lưu.

Bản sao lưu trước khi nâng cấp:
`artifacts/backups/before_business_upgrade_581b266e321a4b6ab40ab2eacc0cd30d.db`.

Chứng cứ máy đọc: `artifacts/business_upgrade/migration-report.json`, `production-migration.json`. Không commit CSDL, backup hoặc dữ liệu thử nghiệm lên Git.

## Benchmark có thể tái hiện

Baseline source: `d92c78f`. Fixture công khai trong source kiểm thử: 18 nhân sự SHIFT, tất cả là leader, mỗi người có một quyền ca, chu kỳ 3 trực / 3 nghỉ; ngưỡng đêm 3 là thiết lập **chỉ dùng cho fixture**. ANNUAL có yêu cầu cố định để kiểm tra đủ 12 tháng và seam. REPAIR bỏ một ca sáng ngày 01/01/2028. Không thay cấu hình vận hành thật.

| Chỉ tiêu | Trước | Sau |
|---|---:|---:|
| ANNUAL đủ 12 tháng, xác nhận thành công | 6,131 s | 4,613 s |
| REPAIR tháng | 3,663 s | 3,439 s |
| Ô thay đổi | 2 | 2 |
| Nhân sự ảnh hưởng | 2 | 2 |
| Nghỉ ngắn mới | 0 | 0 |
| Preview đổi ca V2 | Chưa có | 0,0247 s |
| Validate + commit đổi ca V2 | Chưa có | 0,0292 s |

Vector Year Balance giống nhau: `[0,0,0,0,0,0,1430,0,0,-260,8,0]`. Vector REPAIR trước/sau cũng bằng nhau:

```text
[2,1,2,[0,0],0,2,2,
 [[0,0,1,162,0],[0,0],[1,1],[0,0],[2,252],
  [0,0,1],[1,66,2,1],[0,0,0,0],[0]]]
```

Đây là một lượt đo trên fixture với quyền ca đơn giản và bộ annual cố định; không kết luận hệ thống nhanh hơn theo tỷ lệ này, không coi đây là bằng chứng cân bằng tối ưu trên toàn bộ dữ liệu thật. Cân bằng Repair ở fixture không mua thêm ô đổi và giữ nguyên vector; không thay ngầm thứ tự R1–R8 hoặc ngân sách +2. Cơ chế hiện có cho phép chỉnh cấu hình 0–2 ô bổ sung trong giới hạn tổng số ô, nhưng không cam kết mọi trường hợp có thể cải thiện công bằng.

Tái hiện:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/benchmark_business.py --root <checkout> --output artifacts/business_upgrade/benchmark.json
```

Kết quả gốc: `benchmark-before.json`, `benchmark-after.json` trong `artifacts/business_upgrade/`.

## Kiểm thử

Kết quả cuối: **488 test regression PASS, 0 skip**; chạy riêng nhóm bị ảnh hưởng theo source cuối **32/32 PASS** (gồm 11 test nghiệp vụ mới); **12/12 component test PASS**; TypeScript check, production build và browser E2E PASS. Một lượt nhóm liên kết chạy đồng thời với regression cho số ô khác kỳ vọng ở Solver có ngân sách 14 giây; chạy riêng case đó và toàn nhóm 32 test đều PASS. Chưa kết luận nguyên nhân chỉ từ một lượt đo; giữ nguyên test và ghi nhận độ nhạy ngân sách để tiếp tục theo dõi, không nới assertion.

Backend mới kiểm tra: phê duyệt/tạo V2, phê duyệt lặp lại, nguồn V1/V2 tách biệt, ví dụ ledger 6/5 so với 8/3, đổi hai/bốn ô, thiếu người, thiếu ĐĐPT, thiếu gối ca, cấu hình nhu cầu 3→4, missing history không báo OK, stale revision, rollback khi ghi nhật ký lỗi, kiểm tra tháng sau đã công bố, tháng 12→1, migration không đoán phê duyệt, API tải lại và thống kê năm không đổi khi V2 đổi. Ví dụ ledger 6/5–8/3 là unit fixture kiểm tra nguồn dữ liệu, không phải lịch staffing đã phê duyệt qua Validator.

Component tests giữ các test cũ và thêm kiểm tra ba lựa chọn V0/V1/V2, cảnh báo chưa có auth và trạng thái chưa có lịch. Browser E2E thực tế trên CSDL fixture riêng cổng 8877 đã đi qua: chọn V1 → phê duyệt → V2 → chọn hai ô → preview → xác nhận → reload, đối chiếu lịch còn nguyên, dashboard năm không đổi, đủ 9 hàng kiểm tra và không có JavaScript error.

Log: `regression-final.txt`, `affected-final.txt`, `new-tests.txt`, `browser-e2e.json`, ảnh `browser-v2.png`. Tổng số test và kết quả cuối được ghi ở cuối log tương ứng. Toàn bộ hard rules cũ vẫn được kiểm tra bởi bộ regression; không xóa hoặc skip test cũ.

## File và trách nhiệm

- `autoshift5/business.py`: vòng đời, guard, history routing, approved ledger, metrics, approval, swap transaction.
- `autoshift5/business_api.py`: DTO và API lịch nghiệp vụ, export, dashboard năm.
- `autoshift5/models.py`, `db.py`: ba bảng, constraints và trigger audit/approval.
- `repository.py`, `services.py`: chọn baseline V1/V0, gắn bản nháp, lịch sử V2 và ngăn ghi đè V1 đã duyệt.
- `repair_balance_context.py`: context công bằng chính thức tách khỏi boundary vận hành.
- `cascade_service.py`, `cascade_worker.py`: bảo vệ V1 đã duyệt, dùng V2 ở frontier hard rules.
- `year_clear.py`: archive tham chiếu nghiệp vụ khi reset kế hoạch, chặn lịch đã duyệt.
- `migrations/versions/0002_business_lifecycle.py`, `migrations/env.py`: nâng cấp cộng thêm, đóng engine sau migration trên Windows.
- `frontend/src/components/BusinessSchedule.vue`, `ScheduleGrid.vue`, `App.vue`: ba lịch, bảng check, preview, swap, rollback có kiểm tra, dashboard và lịch sử kỹ thuật thu gọn.
- `tests/test_business_lifecycle.py`, `BusinessSchedule.test.ts`: kiểm thử mới.
- `scripts/upgrade_business.py`, `benchmark_business.py`, `e2e_business.cjs`: backup/migration, benchmark và browser test.
- `README.md`, `docs/BUSINESS_LIFECYCLE.md`, tài liệu này: sử dụng, schema, data flow, API, khởi chạy và giới hạn.

Các file engine `core/`, `validator/`, input Excel, rule JSON, checkpoint và các lịch gốc không thay đổi trong nâng cấp này.

## Giới hạn cần quản lý

1. Chưa có authentication và role authorization cho môi trường nhiều người dùng; chỉ hỗ trợ localhost. Actor/consent là khai báo.
2. Không tự phê duyệt hoặc chuyển đổi 13 lịch lịch sử khi thiếu chứng cứ. Sổ công bằng sẽ hiển thị thiếu V1 cho đến khi có phê duyệt rõ ràng.
3. Giao diện đổi ca phục vụ hai người trong một tháng. API nhận change set nhiều ô; chưa có UI giao dịch đổi ca xuyên hai tháng. Vi phạm tháng sau đã công bố bị chặn.
4. Chỉ tiêu nghỉ cuối tuần cần ngày giáp tháng/năm; thiếu lịch chính thức được ghi pending. Không coi thiếu dữ liệu là nghỉ đủ hoặc hợp lệ.
5. Lịch có CT/DT/T thiếu giờ làm/policy vẫn không đủ điều kiện phê duyệt. Không nới hard rules để cho qua.
6. Benchmark fixture chưa thay thế đánh giá tải nhiều người dùng hoặc hiệu năng năm với tập nhân sự, nguyện vọng và quyền ca đầy đủ của đơn vị.
