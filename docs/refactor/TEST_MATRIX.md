# Ma trận kiểm thử AutoShift

Đối chứng source `fe83cce`; nghiệm thu source nhánh `refactor/consistency-and-performance`. Kết quả dưới đây lấy từ các lần chạy thật, không lấy từ việc tìm thấy tên test. Backend cuối: **579 PASS, 0 FAIL, 0 ERROR, 0 SKIP**, 561,471 giây trong unittest (563,32 giây cả runner). Frontend: **22 PASS**, typecheck và production build thành công.

## Cách đọc bằng chứng

- `tests/` kiểm tra domain, mô hình CP, Validator độc lập, dịch vụ, transaction và một số đường HTTP bằng TestClient. PASS ở nhóm này không có nghĩa mọi nút đã được bấm bằng trình duyệt.
- `scripts/e2e_*.cjs` chạy Chromium trên server thật, DB fixture riêng ở cổng 8880; xác minh đường DB trước khi thao tác. Kiểm tra nội dung, state, lịch sử và reload, không chỉ status HTTP.
- Cột kết quả của bảng nghiệp vụ là kết quả thực thi các test được dẫn. Phụ lục API là danh mục đường vào và nhóm regression tương ứng; phân biệt kiểm tra ở tầng nghiệp vụ với HTTP/E2E.
- Danh sách từng test cuối tài liệu được đối chiếu với log unittest. Nếu sinh lại không có log, công cụ ghi `NOT_RUN`; không tự đánh PASS.
- Raw logs/DB/browser artifacts nằm trong `artifacts/refactor/`, không commit dữ liệu nhân sự. Các lệnh tái lập ở cuối tài liệu.

## CSDL, dữ liệu và tính nhất quán

| Chức năng / module | Kịch bản và kết quả mong đợi | Test / bằng chứng | Thực tế |
|---|---|---|---|
| Khởi tạo / migration | DB mới, mở lại DB, nâng từ 0001 và 0008, chạy lặp; schema 0009, không mất dữ liệu | `test_refactor_database`, `test_v50`, `test_business_lifecycle`; runner fresh-schema | PASS |
| Nâng DB có V1/V2 | Backup WAL, so từng dòng/cột cũ và con trỏ/cells; chỉ bỏ V0 dẫn xuất | `test_upgrade_with_official_v1_v2_keeps_every_legacy_row`; migration-copy | PASS |
| Migration lỗi | V0 kép bất đồng: từ chối, giữ schema và backup | `test_conflicting_legacy_v0_refuses_upgrade_and_preserves_schema` | PASS |
| FK / unique / bất biến | Chặn tham chiếu sai tháng, sửa/xóa snapshot/cells/audit, yêu cầu trùng; rollback | `test_refactor_database`, `test_v50`, `test_overtime`, `test_admin_support` | PASS |
| Backup / phục hồi | Có cả WAL; mở DB backup và đối chiếu dữ liệu | `test_backup_has_wal_data`, test migration/clear; clean checkout mở DB mới | PASS |
| Ghi nhiều bước | Lỗi giữa swap, chốt, annual, clear: không lưu một phần | `test_business_lifecycle`, `test_v50.AnnualTests`, `test_year_clear` | PASS |
| CAS / ghi đồng thời | Revision cũ bị 409, khóa SQLite tạm thời rồi retry đúng một lần | `test_optimistic_lock`, `test_job_recovery` | PASS |
| Hiệu lực đầu vào | Tháng/năm khác không gây stale tùy tiện; thay input/ledger/biên liên quan bị chặn | `test_input_dependencies` (7), stale tests trong `test_replan`, `test_v50` | PASS |
| GET thuần đọc | Xem V0/V1/năm/export không tạo lifecycle, không bump revision | `test_all_business_gets_leave_empty_lifecycle_and_revision_unchanged` | PASS |
| Kiểm tra DB bổ sung | Snapshot digest, full grid, FK, con trỏ và JSON revision/job refs | `scripts/check_database.py`: bản sao 273 snapshot/113 version/72.345 cells và DB E2E; fault smoke chèn digest/ref sai phải phát hiện | PASS |

## Nhân sự, đăng ký và cấu hình

| Chức năng / module | Happy path, giới hạn và failure case | Test | Thực tế |
|---|---|---|---|
| Nhân sự / `services`, `effective_staff` | Thêm/sửa roster, thu hồi quyền, ngừng tham gia, SHIFT↔ADMIN, ĐĐPT theo ngày; snapshot cũ bất biến | `test_effective_inputs`, `test_replan`, `test_year_balance`; E2E management | PASS |
| Quyền ca từng phần tháng | Ngày trước/tại/sau hiệu lực; grant quan hệ và override có thứ tự thống nhất CP/Validator; sửa cả tháng giữ phần ngoài tháng | `test_effective_inputs` (7) | PASS |
| ADMIN / `admin_support` | Mặc định chưa khai báo giữ true, bật/tắt, đầu/cuối khoảng đóng, ngoài khoảng, qua tháng/năm, overlap mâu thuẫn, đổi nhóm | `test_admin_support`, `test_admin`, `test_effective_inputs`; E2E admin_support | PASS |
| Quyền ADMIN trong lịch | Cấm tuyệt đối khi không được hỗ trợ; vẫn kiểm tra quyền ca/lễ/cuối tuần/ĐĐPT/cap; cảnh báo lịch đã duyệt mà không sửa | `test_admin_support`, `test_direct_swap`, `test_replan`; E2E admin_support | PASS |
| Yêu cầu cứng / `services` | OFF/BKD/CT/DT/T/ca cố định, theo khoảng/qua tháng, xung đột và thay thế rõ, hủy, revision, trạng thái APPLIED | `test_v50` RequestTests và RepairTests, `test_input`, `test_repair_reference`; E2E management/business | PASS |
| Nguyện vọng | PREFER_OFF/WORK/SHIFT, AVOID_SHIFT, trọng số, ID/ca/ngày sai, sửa/xóa và tính penalty | `test_preferences`, `test_validator56`; E2E management | PASS |
| Nhu cầu / rule / công chuẩn / lễ | Override từng ngày, đúng min/max/leader, cấu hình sai, target thiếu/vượt, công tắc mềm, policy giờ phi ca | `test_staffing`, `test_credits`, `test_v50`, `test_work_time_toggle`, `test_input`; E2E management | PASS |
| Excel import | Dry-run, tương đương source, lặp không trùng, sheet sai, request mâu thuẫn phải rollback | `test_v50.ImportTests`, `test_input`, `test_validator51` | PASS |

## Solver, vòng đời lịch và cân bằng

| Chức năng / module | Kịch bản và kết quả mong đợi | Test / bằng chứng | Thực tế |
|---|---|---|---|
| FRESH / RESUME | Lập mới; lập lại với CT/BKD; checkpoint hợp lệ, đổi hard/soft/source, prefix chỉ tái dùng khi có proof | `test_v50`, `test_checkpoint`, `test_engine`, `test_clean_release` | PASS |
| Trạng thái Solver | OPTIMAL/FEASIBLE/UNKNOWN/INFEASIBLE, timeout/cancel phân biệt; không nhận nghiệm sai hard/score | `test_v50`, `test_engine`, `test_lns`, `test_adaptive`; benchmark 9 cases | PASS |
| ANNUAL | 12 tháng năm nhuận, 28/29/30/31 ngày, đăng ký, biên, failure tháng thứ hai không lưu phần; confirm cả gói | `test_v50.AnnualTests`, `test_year_balance`, `test_year_clear`; workflow benchmark 3 lần mỗi phía | PASS |
| YEAR BALANCE | Công/ca/đêm/lễ/cuối tuần; tính tay, CP và kiểm tra độc lập; tham gia một phần năm, nhóm thay đổi, khóa V1 | `test_year_balance`, `test_effective_inputs`, `test_overtime`, `test_read_views` | PASS |
| REPAIR ổn định | Không có yêu cầu mới: 0 ô; OFF/BKD/CT/DT, nhiều người, ca cố định, scope/locks/as_of, mới/ngừng nhân sự | `test_v50.RepairTests`, `test_repair_reference`, `test_replan`, `test_admin_support` | PASS |
| REPAIR tối thiểu | Dữ liệu nhỏ chứng minh R1, max_changes=0 vô nghiệm, đổi loại ca tính đúng 1 ô, không nới hard | `test_small_r1_optimum_and_cell_limit`, `test_shift_to_shift_counts_one_cell` | PASS |
| REPAIR cân bằng | Chỉ thêm trong quota 0–2, không tăng nguồn lực/nghỉ ngắn; thêm ô phải cải thiện ledger | `test_repair_balance`; `test_default_balanced_cascade_preserves_quota_and_improves_ledger_if_using_extra_cells` | PASS |
| CASCADE / liên kết | Cộng thay đổi toàn gói, mở tháng sau, biên T12/T1, giới hạn tháng/ô, từ chối biên xung đột, không lưu partial | `test_cascade` (8), `test_v50`, `test_year_clear` | PASS |
| REPLAN | Giảm/thêm SHIFT, đổi nhóm/ĐĐPT/quyền/định biên, giữa tháng, nhiều revision, thiếu người; preview không tạo revision | `test_replan`, `test_admin_support`, `test_overtime`; E2E replan | PASS |
| Bảo toàn quá khứ | V0 cũ, V1 chốt, V2 và audit không bị thay; V0 mới/revision cập nhật cùng transaction | `test_replan`, `test_refactor_database`, `test_effective_inputs`; E2E replan | PASS |
| Nguồn ledger / biên | Ledger từ V1 chốt+V0; 5 ngày hard từ V2, ngày thứ sáu chất lượng từ V1; không dùng V2 cho công bằng | `test_effective_inputs`, `test_business_lifecycle`, `test_input_dependencies`, `test_overtime` | PASS |
| V0 → V1 → V2 | Draft nhiều lần, công bố dự kiến lại, chốt V1 tạo V2; state sai/hard fail/stale không ghi | `test_business_lifecycle`, `test_v1_publications`, `test_v50`; E2E business | PASS |
| Mở lại / chốt lại | Mở V1 đã chốt, lưu V2/swap cutoff cũ, lập/repair/chốt thay toàn V2 đúng yêu cầu, từ chối thiếu quyền trạng thái | `test_v1_reopening`, `test_v1_publications`; E2E business | PASS |
| Sửa / khôi phục version | Tạo child, compare, snapshot lịch sử, không sửa cells đã xác nhận | `test_v50`, `test_repair_reference`, `test_refactor_database` | PASS |
| Clear năm | Preview, bảo vệ lịch đã dùng/chốt, backup fail/stale/job active/idempotence, lưu lịch sử và tái lập năm | `test_year_clear` (14) | PASS |

## Hard rules và các tầng mục tiêu

Danh mục tự động đầy đủ nằm ở [RULES_AND_OBJECTIVES](../RULES_AND_OBJECTIVES.md). Mỗi nhóm dưới có kiểm tra hợp lệ và vi phạm; các giới hạn số có kiểm tra tại/vượt ngưỡng. Các ràng buộc một trạng thái/quyền/mã là điều kiện tập hợp, không có ngưỡng số riêng để dựng thêm một test hình thức.

| Rule / objective | Đối chứng, giới hạn và biên | Test chính | Thực tế |
|---|---|---|---|
| INPUT_GRID/HISTORY/CONFIG | Thiếu/thừa/trùng/ID lạ, mã sai, thiếu lịch sử; không điền OFF | `test_validator51`, `test_validator52`, `test_input`, `test_sequences`, `test_repair_reference` | PASS |
| A01–A05, C_DEMAND | Ca rỗng/thiếu/đủ/thừa, thiếu/đủ ĐĐPT, max, một mã/ngày, demand override | `test_staffing`, `test_validator52`, `test_credits` | PASS |
| A06, D_ALLOWED | Thuộc/không thuộc quyền; ngày hiệu lực đầu/cuối; CP và Validator đối chiếu | `test_staffing`, `test_admin_support`, `test_effective_inputs`, `test_validator52` | PASS |
| A07 | Đúng/thiếu người gối ca, biên ngày đầu, thiếu Previous | `test_continuity`, `test_staffing`, `test_business_lifecycle` | PASS |
| B01 / B03 | 3/4 đêm và 5/6 ngày trong fixture; cấu hình khác; biên tháng, mã phi ca ngắt chuỗi | `test_sequences`, `test_validator52`, `test_v50` | PASS |
| B02 / B04 / B05 | Cặp cấm độc lập giờ nghỉ; đúng min và dưới min, qua OFF/qua tháng, giờ qua nửa đêm | `test_transitions`, `test_validator53`, `test_business_lifecycle` | PASS |
| B_WORK_TIME | Bật/tắt, có/thiếu policy, CT/DT/T/BKD; thiếu dữ liệu NOT_CHECKED, công tắc tắt giữ trạng thái OFF | `test_work_time_toggle`, `test_validator53`, `test_v50` | PASS |
| C_REQUEST_NONSHIFT / C08 / C_CODES | Đúng/sai yêu cầu, T của SHIFT, đào tạo tự phát, CT/DT/BKD/ca cố định | `test_admin`, `test_credits`, `test_validator52`, `test_repair_reference` | PASS |
| C_CREDIT / C_TARGET | Công từng mã tính tay, target cá nhân, thiếu/vượt; thiếu không phải vô nghiệm | `test_credits`, `test_admin`, `test_validator54`, `test_overtime` | PASS |
| D06 / D_T | Cap đúng/vượt kể cả cố định, ngày thường/lễ/cuối tuần, ca thay T | `test_admin`, `test_validator52`, `test_admin_support` | PASS |
| Stage 3 | CP bằng công thức độc lập, quyền/nhân sự khác nhau, ưu tiên vượt công rồi ADMIN trước cân bằng | `test_model_builder`, `test_engine`, `test_admin`, `test_quality` | PASS |
| E01 / E02 | Cân loại ca/đêm theo quyền/công chuẩn, max/tổng và khóa tầng | `test_quality`, `test_night_balance`, `test_engine` | PASS |
| E03a / E03b | Lễ/cuối tuần tách nhau, không đếm trùng, vector v2/compatibility | `test_day_balance`, `test_day_balance_v2`, `test_validator54` | PASS |
| E04a / E04b | OFF lẻ/cụm/cuối tuần theo giờ, thiếu biên báo chờ; giữ lịch import khi chưa có planning tháng trước | `test_rest_balance`, `test_read_views`, `test_validator55` | PASS |
| E05 / E06 | Luân phiên linh hoạt, cửa sổ 7 ngày, nghỉ ngắn, trọng số nguyện vọng; CP/score độc lập | `test_rotation`, `test_flexible49`, `test_preferences`, `test_validator55`, `test_validator56` | PASS |
| Giữ tầng trước | FEASIBLE không tự thành proof, checkpoint/source/score thay đổi, ALNS/LNS không phá hard/cận đã khóa | `test_engine`, `test_checkpoint`, `test_adaptive`, `test_lns`, `test_clean_release` | PASS |

## Đổi ca, thống kê và xuất dữ liệu

| Chức năng | Kịch bản / kết quả mong đợi | Test | Thực tế |
|---|---|---|---|
| V2 trực tiếp | Đổi hợp lệ 2/4 ô, nhiều lần, idempotence, reload giữ log; sai định biên/ĐĐPT/quyền/nghỉ/chuỗi/ADMIN/biên bị từ chối | `test_direct_swap`, `test_business_lifecycle`, `test_admin_support`; E2E business/admin_support | PASS |
| Swap concurrent | Input/operational revision cũ; lỗi giữa transaction không sửa cells/revision/audit | `test_business_lifecycle`, `test_direct_swap` | PASS |
| Thống kê tháng/năm | Công chuẩn/vượt, ca loại/đêm/lễ/cuối tuần/ADMIN, tính tay; lazy năm chưa tải hiển thị “—” | `test_credits`, `test_year_balance`, `test_business_lifecycle`, `test_read_views`; Vitest metric tests | PASS |
| Thêm giờ | 45/30/30 phút theo ca, 480 phút/công mặc định; policy bật/tắt, draft/confirm/cancel/edit/audit, nhiệm vụ tính một lần | `test_overtime`; E2E overtime | PASS |
| Công quy đổi | V1 chốt+V0, không V2; đã ghi nhận/dự kiến/mục tiêu theo tham gia SHIFT; không thay công cơ bản/chuẩn/vượt | `test_overtime`, `test_effective_inputs`, `test_read_views` | PASS |
| Lịch sử / Excel | Snapshot cũ không đổi khi sửa input, export còn chạy khi input mới sai; quyền/ĐĐPT theo ngày; file HTTP được dọn | `test_read_views`, `test_v50`, `test_replan`, `test_overtime`; E2E management/replan/overtime | PASS |

## E2E, khôi phục và cài sạch

| Nhóm | Đã chạy thật | Kết quả |
|---|---|---|
| Business browser | V1 dự kiến/repair/công bố/chốt, 9 dòng check, swap V2, reload, ledger độc lập, mở/chốt lại | PASS |
| REPLAN browser | Preview, chạy, xem thay đổi, apply, revision lịch sử | PASS |
| Overtime browser | Policy, nhập/sửa/xác nhận nhiệm vụ, bảng công, xuất | PASS |
| ADMIN browser | Mặc định/ngoại lệ, quyền hiện hành, cảnh báo và bảo toàn lịch duyệt | PASS |
| Management browser | Nhân sự, request, preference, rule revision, lễ hiện tại so snapshot, lịch sử, khởi chạy/hủy Repair không để version partial, Excel/reload | PASS: 10 checks, 0 page errors, 0 console warnings |
| Frontend units | 8 file / 22 tests, typecheck, build; quyền, metrics, business panel, workflow client | PASS |
| Worker bị kill | Dừng process con thật; không partial version; restart đánh INTERRUPTED/requeue, retry DB locked | PASS: `test_job_recovery` (3) |
| Job lỗi/hủy/timeout | Không overwrite lịch tốt, trạng thái phân biệt, có thể chạy lại | PASS: `test_v50`, `test_cascade`, `test_replan`, `test_job_recovery` |
| Import/request lỗi | Invalid schema/Excel, dữ liệu thiếu, CAS/stale, nguồn không nhất quán; thông báo và rollback | PASS: `test_input`, `test_v50`, `test_refactor_database`, `test_input_dependencies` |
| Clean install | Checkout Git riêng, venv mới + pip requirements; npm ci từ lock; CLI init/help, 26 backend targeted, 22 Vitest/typecheck/build | PASS: `clean-verification.json` |
| Full backend sạch | Source cuối, checkout/venv mới, toàn bộ Solver/Validator/backend | PASS: 579/579, 0 fail/error/skip; `clean-backend-complete.txt` |
| Clean browser | Source checkout sạch + venv mới + npm dependencies mới, server/browser business thật, SQLite integrity | PASS: `qa-clean-checkout/results.json`, 9 bước |
| Clean release QA | Chạy lại cả 5 browser flows cùng frontend/architecture/schema/integrity trên checkout sạch; truyền đường dẫn Playwright/Chromium rõ ràng | PASS: `qa-clean-release/results.json`, 21 PASS / 0 FAIL / 0 BLOCKED |
| Nâng bản đang dùng | Backup, migration 0008→0009, mọi dòng cũ/con trỏ/profile không đổi, revision 94 và overtime bật giữ nguyên; API + browser 1.302 cells | PASS: `live-migration.json`, `live-after.json`, `live-integrity.json`, `live-browser.json` |

## Những điều chỉnh fixture đã công khai

1. Kiểm tra stale trước kia chỉ tăng global revision. Với dependency theo phạm vi, fixture nay thực sự đổi holiday/lock liên quan. Giữ nguyên assertion STALE và không lưu kết quả; thêm test thay đổi không liên quan vẫn hợp lệ.
2. Clear năm từng chọn ba request theo UUID ngẫu nhiên, có thể lấy request CANCELLED rồi bật lại, vi phạm unique trước khi gọi Clear. Tái hiện được trên source cũ bằng UUID cố định. Fixture nay chọn request APPLIED; không sửa assertion bảo toàn dữ liệu.
3. Test CASCADE cũ đòi đúng 2 ô ở tháng sau nhưng mặc định có bước cân bằng được phép thêm tối đa 2 ô. Lỗi 4-vs-2 đã xuất hiện ở baseline. Test R1 nay khai báo `repair_balance=False`, giữ mọi assertion cũ. Một test riêng chạy đúng mặc định, kiểm quota, ledger phải tốt hơn nếu dùng thêm ô, không tăng nghỉ ngắn và không áp dụng lịch trước xác nhận. Không đổi thuật toán, objective hoặc quota để làm test qua.

## Tái lập

```powershell
python -X utf8 scripts/run_tests.py
python -X utf8 scripts/verify_project.py --node <node.exe>
python -X utf8 scripts/check_database.py --db <backup-copy.db> --output artifacts/integrity.json
python -X utf8 scripts/document_reference.py --test-log artifacts/refactor/full-backend-complete.txt
```

`verify_project.py` không chạy benchmark nhiều lần để tránh trộn tải CPU vào phép đo. Benchmark chạy riêng theo FINAL_REPORT. Playwright cần Chromium có sẵn hoặc `PLAYWRIGHT_MODULE`/`CHROMIUM_PATH`. Không trỏ các fixture browser vào DB thật. Artifact của các lượt thất bại trung gian vẫn giữ nguyên; kết quả cuối chỉ trích log thành công mới nhất.

## Danh mục API và từng test backend

<!-- TEST_REFERENCE -->

### API entry points

Mapping below identifies the regression group, not an assertion that every endpoint has a dedicated HTTP happy-path test. Domain/service checks and browser checks are distinguished in the matrix above. CLI and indirect worker entry points are listed in MODULE_INVENTORY.

| Method | Path | Router | Regression group |
|---|---|---|---|
| GET | /api/admin-support | autoshift5/admin_support.py | test_admin_support, test_admin, test_effective_inputs; e2e_admin_support |
| PUT | /api/employees/{employee_id}/admin-support | autoshift5/admin_support.py | test_admin_support, test_admin, test_effective_inputs; e2e_admin_support |
| POST | /api/admin-support/exceptions | autoshift5/admin_support.py | test_admin_support, test_admin, test_effective_inputs; e2e_admin_support |
| PUT | /api/admin-support/exceptions/{exception_id} | autoshift5/admin_support.py | test_admin_support, test_admin, test_effective_inputs; e2e_admin_support |
| DELETE | /api/admin-support/exceptions/{exception_id} | autoshift5/admin_support.py | test_admin_support, test_admin, test_effective_inputs; e2e_admin_support |
| GET | /api/health | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/import | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/months | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/months/{month_id}/calendar | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/months/{month_id}/inputs | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/employees | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| PUT | /api/employees | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| DELETE | /api/months/{month_id}/employees/{employee_id} | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/requests | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/requests/batch | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/requests/{request_id}/status | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/requests/{request_id}/revisions | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| PUT | /api/preferences | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| DELETE | /api/preferences/{preference_id} | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/preferences | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/months/{month_id}/rules | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| PUT | /api/months/{month_id}/rules | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| PUT | /api/months/{month_id}/configuration | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| PUT | /api/months/{month_id}/validation-work-policy | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| PUT | /api/locks | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/jobs | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/jobs | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/jobs/{job_id} | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/jobs/{job_id}/cancel | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/jobs/{job_id}/confirm | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/jobs/{job_id}/events | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/versions/{version_id}/validate | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/versions/{version_id}/snapshot | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/versions/compare | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/versions/{version_id}/confirm | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/versions/{version_id}/edit | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/versions/{version_id}/restore | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/versions/{version_id}/export | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/annual-plans | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/annual-plans | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/annual-plans/{plan_id} | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/annual-plans/{plan_id}/clear-preview | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/annual-plans/{plan_id}/clear | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| POST | /api/annual-plans/{plan_id}/confirm | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/annual-plans/{plan_id}/export | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/audit | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /{path:path} | autoshift5/api.py | test_v50, test_year_clear, test_work_time_toggle, test_input_dependencies, test_read_views; e2e_management |
| GET | /api/business/months/{month_id}/export | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| GET | /api/business/months/{month_id} | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| POST | /api/business/months/{month_id}/draft | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| POST | /api/business/months/{month_id}/approve | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| GET | /api/business/months/{month_id}/reopen-preview | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| POST | /api/business/months/{month_id}/reopen | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| GET | /api/business/months/{month_id}/recovery/{recovery_id} | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| POST | /api/business/months/{month_id}/publish-preliminary | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| POST | /api/business/months/{month_id}/swap-preview | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| POST | /api/business/months/{month_id}/swap | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| GET | /api/business/months/{month_id}/swaps | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| GET | /api/business/years/{year} | autoshift5/business_api.py | test_business_lifecycle, test_direct_swap, test_v1_publications, test_v1_reopening, test_read_views; e2e_business |
| GET | /api/overtime/policy | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| PUT | /api/overtime/policy | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| GET | /api/overtime | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| POST | /api/overtime | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| PUT | /api/overtime/{entry_id} | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| POST | /api/overtime/{entry_id}/status | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| GET | /api/overtime/{entry_id}/history | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| GET | /api/work-credit/{year} | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| GET | /api/overtime-export | autoshift5/overtime_api.py | test_overtime; e2e_overtime |
| POST | /api/annual-plans/{plan_id}/replan-preview | autoshift5/replan_api.py | test_replan; e2e_replan |
| POST | /api/annual-plans/{plan_id}/replan | autoshift5/replan_api.py | test_replan; e2e_replan |
| GET | /api/annual-plans/{plan_id}/replan/{job_id} | autoshift5/replan_api.py | test_replan; e2e_replan |
| POST | /api/annual-plans/{plan_id}/replan/{job_id}/confirm | autoshift5/replan_api.py | test_replan; e2e_replan |
| POST | /api/annual-plans/{plan_id}/replan/{job_id}/discard | autoshift5/replan_api.py | test_replan; e2e_replan |
| GET | /api/annual-plans/{plan_id}/revisions | autoshift5/replan_api.py | test_replan; e2e_replan |
| GET | /api/annual-plans/{plan_id}/revisions/{number} | autoshift5/replan_api.py | test_replan; e2e_replan |
| GET | /api/annual-plans/{plan_id}/revisions/{number}/export | autoshift5/replan_api.py | test_replan; e2e_replan |

### Backend test execution

Evidence: `full-backend-complete.txt`; parsed 579 executed tests.

| Test ID | Source | Result |
|---|---|---|
| `test_adaptive.AdaptiveModelTests.test_local_infeasible_not_proof` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.AdaptiveModelTests.test_reach_bound_and_lock` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_explore_each` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_extend_budget_and_reserve` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_hash_migration_exact` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_high_fraction_capped` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_improve_resets_stall_and_lex` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_no_target` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_remaining_and_invalid` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_stall` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_weight_prefers_productive` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_adaptive.PolicyTests.test_widen_and_mode` | [`test_adaptive.py`](../../tests/test_adaptive.py) | PASS |
| `test_admin.AdminChecksTests.test_admin_t_replaced` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_allowed_days_shifts` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_cap_and_fixed_request` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_disabled` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_fixed_admin_holiday_disabled` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_holiday_credit` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_holiday_toggle` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_invalid_config` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_special_codes_override_t` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminChecksTests.test_validator_illegal_admin` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminSolverTests.test_admin_disabled_even_if_excess` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminSolverTests.test_admin_reduces_excess` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminSolverTests.test_fixed_admin` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminSolverTests.test_integration_sample` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminSolverTests.test_no_admin_when_no_excess` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin.AdminSolverTests.test_support_if_staffing_impossible_without_admin` | [`test_admin.py`](../../tests/test_admin.py) | PASS |
| `test_admin_support.AdminSupportTests.test_api_boundaries_invalid_intervals_stale_and_crud` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_cascade_repairs_both_affected_months` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_conflicting_overlap_shared_endpoint_rejected_atomically_same_value_allowed` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_disabling_exception_restores_default_and_checks_endpoints` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_invalid_snapshot_overlap_fails_config_validation` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_legacy_permissions_unchanged_when_no_personal_setting` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_monthly_repair_removes_forbidden_support_and_preserves_baseline` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_replan_rights_only_creates_revision_without_per_month_config_copy` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_snapshot_and_official_v1_v2_preserved_with_conflict_warning` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_solver_and_validator_agree_on_forbidden_admin_all_shifts` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_swap_uses_live_rights_even_when_approved_snapshot_allowed_admin` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_admin_support.AdminSupportTests.test_three_to_five_admins_in_april_may_then_three_in_june` | [`test_admin_support.py`](../../tests/test_admin_support.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_approval_swap_idempotency_and_ledger_isolation` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_approved_v1_cannot_be_replaced_and_missing_carry_is_na` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_backend_api_refresh_persists_and_year_metrics_ignore_v2` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_check_grid_respects_configured_demand_leaders_and_carry` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_december_to_january_boundary_uses_operational_tail` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_exact_night_ledger_example_6_5_is_not_operational_8_3` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_failed_transaction_rolls_back_assignments_revision_and_audit` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_four_cell_swap_and_boundary_reads_v2` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_invalid_proposal_and_stale_revision_leave_no_writes` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_migration_keeps_legacy_approval_unknown` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_business_lifecycle.BusinessTests.test_valid_local_swap_cannot_break_published_next_month_carry` | [`test_business_lifecycle.py`](../../tests/test_business_lifecycle.py) | PASS |
| `test_cascade.CascadeIntegrationTests.test_changed_revision_rejects_entire_approval` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.CascadeIntegrationTests.test_default_balanced_cascade_preserves_quota_and_improves_ledger_if_using_extra_cells` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.CascadeIntegrationTests.test_fresh_repairs_next_minimally_protects_third_and_confirms_atomically` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.CascadeIntegrationTests.test_repair_counts_root_and_future_and_respects_change_limit` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.CascadeIntegrationTests.test_window_expands_through_two_following_months` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.CascadeIntegrationTests.test_zero_horizon_and_locked_required_cell_never_save_partial` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.LinkedModelTests.test_cancellation_does_not_report_infeasible` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_cascade.LinkedModelTests.test_full_code_quality_matches_independent_across_variable_seam` | [`test_cascade.py`](../../tests/test_cascade.py) | PASS |
| `test_checkpoint.CheckpointTests.test_changed_hard` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_changed_source` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_corrupt` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_pref_only` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_prefix` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_priority` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_replace` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_roundtrip` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_same_input` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_scenario_isolation` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.CheckpointTests.test_score_mismatch` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.ModelTests.test_fixed_model_valid_and_invalid` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.ModelTests.test_resume_proven_prefix_and_changed_preferences` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_checkpoint.ModelTests.test_tie_preserves_best` | [`test_checkpoint.py`](../../tests/test_checkpoint.py) | PASS |
| `test_clean_release.CleanReleaseTests.test_actual_checkpoint_and_scores` | [`test_clean_release.py`](../../tests/test_clean_release.py) | PASS |
| `test_clean_release.CleanReleaseTests.test_change_hard_data_invalidates_proof` | [`test_clean_release.py`](../../tests/test_clean_release.py) | PASS |
| `test_clean_release.CleanReleaseTests.test_change_soft_data_preserves_base_migration` | [`test_clean_release.py`](../../tests/test_clean_release.py) | PASS |
| `test_clean_release.CleanReleaseTests.test_nested_source_change_blocks_migration` | [`test_clean_release.py`](../../tests/test_clean_release.py) | PASS |
| `test_clean_release.CleanReleaseTests.test_no_old_cli` | [`test_clean_release.py`](../../tests/test_clean_release.py) | PASS |
| `test_continuity.ContinuityTests.test_configurable_minimum` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_cross_shift_is_allowed` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_disjoint_allowed_without_A07` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_first_day_no_prior_staff` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_first_day_non_shift_history_not_counted` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_invalid_minimum_rejected` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_missing_history_rejected` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_second_day_disjoint` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_continuity.ContinuityTests.test_valid_month_including_boundary` | [`test_continuity.py`](../../tests/test_continuity.py) | PASS |
| `test_credits.CreditChecksTests.test_T_not_allowed` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_credit_and_requests` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_custom_demand` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_daily_outside_month` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_default_demand_not_preferred` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_duplicate_request` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_excess` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_fixed_and_nonshift_violations` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_invalid_credit_mapping` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditChecksTests.test_invalid_demand` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditSolverTests.test_admin_fixed_shift_blocked` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditSolverTests.test_demand_and_objective` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditSolverTests.test_fixed_requests` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditSolverTests.test_fixed_shift_must_hold` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditSolverTests.test_forbidden_request` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_credits.CreditSolverTests.test_integration_sample` | [`test_credits.py`](../../tests/test_credits.py) | PASS |
| `test_day_balance.DaySolverTests.test_holiday_priority_and_weekend_improve` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DaySolverTests.test_integration_sample_holidays` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DaySolverTests.test_skip_still_locks` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DaySolverTests.test_timeout_fallback` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_calendar` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_count_shift_only_and_admin_excluded` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_e01_choose_high_person` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_e01_mixed_rights_and_ct` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_e01_sample` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_e01_wide_spread_safe` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_holiday_admin_variable_total` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_holiday_bound_no_admin` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_no_days` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_overlap` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance.DayTests.test_weekend_bound` | [`test_day_balance.py`](../../tests/test_day_balance.py) | PASS |
| `test_day_balance_v2.BoundTests.test_admin_allowed_but_not_used` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_no_days` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_nonconsecutive` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_old_and_new` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_overlap_holiday_weekend` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_sample_consecutive` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_single` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_support_relaxation_exhaustive` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_variable_admin` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.BoundTests.test_weekend` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.SolverTests.test_infeasible_trial_no_leak` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.SolverTests.test_integration` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.SolverTests.test_timeout_keeps_incumbent` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_day_balance_v2.SolverTests.test_trial_and_lock` | [`test_day_balance_v2.py`](../../tests/test_day_balance_v2.py) | PASS |
| `test_direct_swap.DirectSwapTests.test_direct_changes_do_not_require_manual_identity_reason_or_consent` | [`test_direct_swap.py`](../../tests/test_direct_swap.py) | PASS |
| `test_direct_swap.DirectSwapTests.test_direct_edit_still_rejects_six_consecutive_shifts_with_correct_staffing` | [`test_direct_swap.py`](../../tests/test_direct_swap.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_admin_becoming_shift_is_included_only_for_participating_days` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_dated_relational_permissions_are_shared_by_solver_and_validator` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_hard_tail_uses_five_v2_days_and_preserves_sixth_v1_day` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_monthly_permission_edit_replaces_partial_grants_and_preserves_other_months` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_partial_shift_month_counts_and_cp_vector_match_by_hand` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_staff_override_retains_precedence_over_relational_envelope` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_effective_inputs.EffectiveInputTests.test_year_balance_without_overtime_keeps_v1_ledger_and_v2_boundary` | [`test_effective_inputs.py`](../../tests/test_effective_inputs.py) | PASS |
| `test_engine.ConfigTests.test_builder_unchanged` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ConfigTests.test_cli_params` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ConfigTests.test_modes` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ConfigTests.test_options_validation` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ConfigTests.test_stage_order_and_budget` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.IntegrationTests.test_model_parity` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.IntegrationTests.test_resume_and_changed_preferences` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_exact_historical_hash` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_hard_changed_no_proof` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_migrate_three_versions` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_modified_new_engine_no_migration` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_modified_old_source_no_migration` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_preferences_changed` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_priority_protection` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.PersistenceTests.test_retain_proof_on_equal` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ReportTests.test_full_report` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ReportTests.test_reject_invalid_schedule` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_engine.ReportTests.test_reject_wrong_score` | [`test_engine.py`](../../tests/test_engine.py) | PASS |
| `test_flexible49.Flexible49Tests.test_across_off` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_actual_scores_independent` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_cp_sat_exact_score` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_excel_roundtrip_and_blank` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_forward_good` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_history` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_migrate_56_revoke_e05_e06` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_reverse_short_first` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_single_type_exempt` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_streak` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_targets` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_flexible49.Flexible49Tests.test_window_missing_boundary` | [`test_flexible49.py`](../../tests/test_flexible49.py) | PASS |
| `test_input.InputTests.test_credit` | [`test_input.py`](../../tests/test_input.py) | PASS |
| `test_input.InputTests.test_credit_codes` | [`test_input.py`](../../tests/test_input.py) | PASS |
| `test_input.InputTests.test_groups` | [`test_input.py`](../../tests/test_input.py) | PASS |
| `test_input.InputTests.test_history` | [`test_input.py`](../../tests/test_input.py) | PASS |
| `test_input.InputTests.test_warning` | [`test_input.py`](../../tests/test_input.py) | PASS |
| `test_input_dependencies.DependencyTests.test_annual_member_requires_atomic_plan_confirmation` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_input_dependencies.DependencyTests.test_local_lock_change_invalidates_and_rolls_back_approval` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_input_dependencies.DependencyTests.test_old_snapshot_without_dependency_proof_uses_conservative_guard` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_input_dependencies.DependencyTests.test_physical_neighbor_changes_invalidate_but_distant_v2_is_not_ledger` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_input_dependencies.DependencyTests.test_queued_repair_survives_unrelated_change_but_cas_remains` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_input_dependencies.DependencyTests.test_unrelated_year_change_does_not_block_approval` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_input_dependencies.DependencyTests.test_year_dependencies_include_future_inputs` | [`test_input_dependencies.py`](../../tests/test_input_dependencies.py) | PASS |
| `test_job_recovery.JobRecoveryTests.test_abrupt_owned_worker_exit_is_failed_without_partial_schedule` | [`test_job_recovery.py`](../../tests/test_job_recovery.py) | PASS |
| `test_job_recovery.JobRecoveryTests.test_locked_database_fails_cleanly_then_same_request_can_be_retried` | [`test_job_recovery.py`](../../tests/test_job_recovery.py) | PASS |
| `test_job_recovery.JobRecoveryTests.test_restart_interrupts_unfinished_job_and_preserves_current_version` | [`test_job_recovery.py`](../../tests/test_job_recovery.py) | PASS |
| `test_lns.ModelTests.test_clone_freeze` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.ModelTests.test_lns_proven_bound_and_lock` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.ModelTests.test_local_infeasible_not_global_proof` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_legacy_exact_hash` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_legacy_hard_change` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_no_outside` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_rotation_boundary` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_seed` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_single_and_empty` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_staff_neighborhood` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_target_contains_focus` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_time_window` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_lns.NeighborhoodTests.test_widen` | [`test_lns.py`](../../tests/test_lns.py) | PASS |
| `test_model_builder.ModelBuilderTests.test_no_shift` | [`test_model_builder.py`](../../tests/test_model_builder.py) | PASS |
| `test_model_builder.ModelBuilderTests.test_one_shift` | [`test_model_builder.py`](../../tests/test_model_builder.py) | PASS |
| `test_model_builder.ModelBuilderTests.test_two_shifts_forbidden` | [`test_model_builder.py`](../../tests/test_model_builder.py) | PASS |
| `test_model_builder.ModelBuilderTests.test_variable_counts` | [`test_model_builder.py`](../../tests/test_model_builder.py) | PASS |
| `test_night_balance.NightCheckTests.test_counts_only_night` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_divisible_bound` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_group_scores` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_groups` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_multiple_groups_bound` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_same_e01_different_e02` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_sample_lower_bound` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightCheckTests.test_zero_groups` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightSolverTests.test_e02_improves_same_e01` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightSolverTests.test_forced_imbalance_soft` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightSolverTests.test_integration_two_scenarios` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightSolverTests.test_no_groups` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_night_balance.NightSolverTests.test_refine_timeout` | [`test_night_balance.py`](../../tests/test_night_balance.py) | PASS |
| `test_overtime.OvertimeTests.test_api_filters_confirmation_audit_export_and_late_entries` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_balance_job_confirmation_keeps_v1_and_physical_v2_distinct` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_converted_year_windows_keep_global_change_cap_and_valid_seams` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_custom_rates_and_denominator_are_input_values` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_disabled_keeps_original_year_score` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_exact_minutes_and_different_shift_types` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_fresh_month_uses_captured_annual_ledger_and_converted_refinement` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_late_confirmation_is_captured_by_next_february_job_only` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_month_export_uses_captured_minutes_not_live_edits` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_only_confirmed_captured_and_edit_revokes_credit_without_mutating_snapshot` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_real_annual_generation_captures_policy_and_confirms_v0_atomically` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_repair_no_new_request_can_gradually_reduce_duty_after_outside_work` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_replan_includes_annual_manual_minutes_and_cp_objective_matches` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_replan_overtime_only_runs_and_creates_revision_on_confirmation` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_v2_swaps_do_not_change_annual_credit` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_year_balance_counts_january_manual_work_when_solving_february` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_overtime.OvertimeTests.test_year_cp_matches_integer_ledger_without_rounding_or_duplicate_entries` | [`test_overtime.py`](../../tests/test_overtime.py) | PASS |
| `test_preferences.PreferenceTests.test_admin_off_not_t` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_demo` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_duplicate` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_hard_conflicts` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_invalid` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_optional_sheet` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_read_sheet` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_semantics` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.PreferenceTests.test_weighted` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.SolverTests.test_lock_previous_score` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_preferences.SolverTests.test_model_score` | [`test_preferences.py`](../../tests/test_preferences.py) | PASS |
| `test_quality.QualityChecksTests.test_equal` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_lex_score` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_one_or_no_allowed` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_only_allowed` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_only_shift_not_admin` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_unequal` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_workforce_no_admin` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualityChecksTests.test_workforce_score` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualitySolverTests.test_disabled` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualitySolverTests.test_exact_balance` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualitySolverTests.test_priority_no_extra_admin` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualitySolverTests.test_sample_both_scenarios` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualitySolverTests.test_timeout_fallback` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_quality.QualitySolverTests.test_unavoidable_gap_is_soft` | [`test_quality.py`](../../tests/test_quality.py) | PASS |
| `test_read_views.ReadViewTests.test_annual_comparison_does_not_group_partial_shift_participation_with_full_month` | [`test_read_views.py`](../../tests/test_read_views.py) | PASS |
| `test_read_views.ReadViewTests.test_annual_credit_queries_do_not_grow_with_number_of_months` | [`test_read_views.py`](../../tests/test_read_views.py) | PASS |
| `test_read_views.ReadViewTests.test_historical_business_exports_do_not_overlay_revoked_admin_rights` | [`test_read_views.py`](../../tests/test_read_views.py) | PASS |
| `test_read_views.ReadViewTests.test_invalid_current_inputs_do_not_prevent_historical_calendar_or_export` | [`test_read_views.py`](../../tests/test_read_views.py) | PASS |
| `test_read_views.ReadViewTests.test_monthly_weekend_metrics_keep_imported_history_without_previous_plan` | [`test_read_views.py`](../../tests/test_read_views.py) | PASS |
| `test_read_views.ReadViewTests.test_year_metrics_are_explicitly_lazy_and_not_filled_with_zero` | [`test_read_views.py`](../../tests/test_read_views.py) | PASS |
| `test_refactor_architecture.ArchitectureTests.test_application_dependencies_have_no_cycles_including_lazy_imports` | [`test_refactor_architecture.py`](../../tests/test_refactor_architecture.py) | PASS |
| `test_refactor_architecture.ArchitectureTests.test_source_cache_reuses_hashes_and_invalidates_when_source_changes` | [`test_refactor_architecture.py`](../../tests/test_refactor_architecture.py) | PASS |
| `test_refactor_database.RefactorDatabaseTests.test_all_business_gets_leave_empty_lifecycle_and_revision_unchanged` | [`test_refactor_database.py`](../../tests/test_refactor_database.py) | PASS |
| `test_refactor_database.RefactorDatabaseTests.test_conflicting_legacy_v0_refuses_upgrade_and_preserves_schema` | [`test_refactor_database.py`](../../tests/test_refactor_database.py) | PASS |
| `test_refactor_database.RefactorDatabaseTests.test_cross_month_references_rejected_in_database` | [`test_refactor_database.py`](../../tests/test_refactor_database.py) | PASS |
| `test_refactor_database.RefactorDatabaseTests.test_historical_first_migration_is_frozen_and_upgrade_is_repeatable` | [`test_refactor_database.py`](../../tests/test_refactor_database.py) | PASS |
| `test_refactor_database.RefactorDatabaseTests.test_upgrade_with_official_v1_v2_keeps_every_legacy_row` | [`test_refactor_database.py`](../../tests/test_refactor_database.py) | PASS |
| `test_refactor_database.RefactorDatabaseTests.test_v0_property_is_derived_and_cannot_be_assigned` | [`test_refactor_database.py`](../../tests/test_refactor_database.py) | PASS |
| `test_repair_balance.RefinementTests.test_cp_matches_independent_annual_monthly_and_night_metrics` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_cp_workload_totals_follow_new_demand_instead_of_old_baseline` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_extra_change_proof_retains_base_certificate_without_false_r1_claim` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_max_changes_and_locked_cells_remain_hard_limits` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_no_change_expired_budget_and_cancel_keep_validated_fallback` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_outside_year_counts_are_fixed_and_missing_months_not_invented` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_real_refinement_improves_load_without_more_short_rest_or_resources` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RefinementTests.test_unsupported_frontier_hours_keep_the_stable_repair` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RepairWorkerTests.test_changed_inputs_in_a_context_month_block_stale_confirmation` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RepairWorkerTests.test_disabled_balance_preserves_old_pipeline` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RepairWorkerTests.test_linked_worker_confirms_atomically` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_balance.RepairWorkerTests.test_local_worker_records_context_summary_and_leaves_live_baseline` | [`test_repair_balance.py`](../../tests/test_repair_balance.py) | PASS |
| `test_repair_reference.ReferenceTests.test_default_legacy_reference_keeps_elapsed_applied_cells_without_approving_v1` | [`test_repair_reference.py`](../../tests/test_repair_reference.py) | PASS |
| `test_repair_reference.ReferenceTests.test_explicit_old_v0_cannot_rewrite_elapsed_applied_assignments` | [`test_repair_reference.py`](../../tests/test_repair_reference.py) | PASS |
| `test_repair_reference.ReferenceTests.test_frozen_request_conflict_names_the_employee_date_and_codes` | [`test_repair_reference.py`](../../tests/test_repair_reference.py) | PASS |
| `test_replan.ReplanTests.test_add_shift_midmonth_has_explicit_history_and_can_apply_then_replan_again` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_approved_v1_v2_stay_unchanged_when_replanning_same_month` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_confirmation_failure_rolls_back_entire_revision_and_all_pointers` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_insufficient_staff_and_demand_change` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_leader_loss_is_enforced_independently_and_infeasible_does_not_change_plan` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_monthly_repair_after_replan_accepts_added_roster_and_compares_versions` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_preview_and_history_api_are_read_only` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_remove_shift_trial_confirm_preserves_old_v0_and_creates_atomic_manifest` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_shift_to_admin_keeps_admin_policy_and_standard_credit` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_staff_changes_revoke_legacy_checkpoint_proofs` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_stale_trial_rejected_and_no_official_revision_created` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_replan.ReplanTests.test_v1_ledger_and_v2_tail_have_separate_sources` | [`test_replan.py`](../../tests/test_replan.py) | PASS |
| `test_rest_balance.RestTests.test_bound` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_history_block` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_holiday_weekend_still_rest_weekend` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_isolated_vs_pair` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_last_day_not_invented` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_long_extra` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_month_ends_sunday` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_night_monday` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_non_shift_not_rest` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_scores` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.RestTests.test_sunday_first` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.SolverTests.test_full_weekend_avoids_monday_night` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.SolverTests.test_model_terms_match_independent` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rest_balance.SolverTests.test_prefers_pair` | [`test_rest_balance.py`](../../tests/test_rest_balance.py) | PASS |
| `test_rotation.BoundTests.test_disabled` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.BoundTests.test_dp_exhaustive` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.BoundTests.test_holiday` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.BoundTests.test_incomplete_weekend` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.BoundTests.test_normal` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_admin_excluded` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_balance_gap` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_change_and_short` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_ct_breaks_pair` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_history` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_invalid_threshold` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_off_breaks_pair` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_same_type` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.RotationTests.test_threshold_equal_not_short` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.SolverTests.test_lex_bound_not_componentwise` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.SolverTests.test_model_matches_score` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.SolverTests.test_prefers_same` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_rotation.SolverTests.test_trial_infeasible_next_integer` | [`test_rotation.py`](../../tests/test_rotation.py) | PASS |
| `test_sequences.SequenceCheckerTests.test_historical_violation_not_rejected_when_new_day_off` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceCheckerTests.test_invalid_limit` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceCheckerTests.test_missing_history` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceCheckerTests.test_night_violation_at_boundary` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceCheckerTests.test_non_shift_codes_break_streak` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceCheckerTests.test_work_violation_at_boundary` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_boundary_nights` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_boundary_non_shift_breaks_streak` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_boundary_work` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_configurable_limits` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_five_shift_days_allowed` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_four_nights_forbidden` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_full_month_with_group_A` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_missing_history` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_six_shift_days_forbidden` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_sequences.SequenceSolverTests.test_three_nights_allowed` | [`test_sequences.py`](../../tests/test_sequences.py) | PASS |
| `test_staffing.StaffingTests.test_admin_disabled_for_trial` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_configurable_limits` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_ineligible_shift` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_invalid_limits` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_no_leader` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_overstaffed` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_understaffed` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_staffing.StaffingTests.test_valid_month` | [`test_staffing.py`](../../tests/test_staffing.py) | PASS |
| `test_transitions.TransitionChecksTests.test_12_hours` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_alternative_midnight_schedule` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_bad_clock_or_offset` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_boundary_rejected` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_exact_min_allowed` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_explicit_independent_of_hours` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_history_across_day_off_when_needed` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_matrix` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_missing_config` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_missing_history` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_no_two_shifts` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionChecksTests.test_off_between` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionSolverTests.test_12_hours_forbidden` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionSolverTests.test_8_hours_allowed` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionSolverTests.test_b02` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionSolverTests.test_boundary` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionSolverTests.test_off_allowed` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_transitions.TransitionSolverTests.test_two_day_gap` | [`test_transitions.py`](../../tests/test_transitions.py) | PASS |
| `test_v1_publications.PublicationTests.test_publication_api_shows_frozen_published_reference_without_creating_v2` | [`test_v1_publications.py`](../../tests/test_v1_publications.py) | PASS |
| `test_v1_publications.PublicationTests.test_publish_then_repair_and_republish_before_finalizing` | [`test_v1_publications.py`](../../tests/test_v1_publications.py) | PASS |
| `test_v1_reopening.ReopeningTests.test_api_archives_logs_and_blocks_v2_while_reopened` | [`test_v1_reopening.py`](../../tests/test_v1_reopening.py) | PASS |
| `test_v1_reopening.ReopeningTests.test_database_protects_old_approval_and_archive` | [`test_v1_reopening.py`](../../tests/test_v1_reopening.py) | PASS |
| `test_v1_reopening.ReopeningTests.test_failure_rolls_back_reopening_clone_revision_and_official_pointer` | [`test_v1_reopening.py`](../../tests/test_v1_reopening.py) | PASS |
| `test_v1_reopening.ReopeningTests.test_preview_readonly_clone_official_v1_preserve_all_history_and_require_repair` | [`test_v1_reopening.py`](../../tests/test_v1_reopening.py) | PASS |
| `test_v1_reopening.ReopeningTests.test_real_repair_refinalization_resets_every_v2_cell_and_stays_idempotent` | [`test_v1_reopening.py`](../../tests/test_v1_reopening.py) | PASS |
| `test_v1_reopening.ReopeningTests.test_stale_confirmation_rejected_without_changes` | [`test_v1_reopening.py`](../../tests/test_v1_reopening.py) | PASS |
| `test_v50.AnnualTests.test_cross_month_repair_fails_closed` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.AnnualTests.test_failure_in_second_month_saves_no_partial_versions` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.AnnualTests.test_real_solver_twelve_month_leap_year_and_atomic_v0` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.ApiTests.test_api_validation_overlay_and_docs` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.ApiTests.test_cross_origin_writes_rejected` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.ApiTests.test_staffing_schema_rejects_missing_fields` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.ApiTests.test_validation_hours_are_explicit_and_versioned` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_backup_has_wal_data` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_bulk_cross_month_and_rollback` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_cancelled_job_no_version` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_confirm_stale_pointer_rejected` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_conflict_and_explicit_replacement` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_db_fresh_and_resume_real_solver` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_dry_run_and_equivalence` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_fresh_boundary_conflict_is_not_stale_real_solver` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_fresh_rebuild_existing_month_with_new_ct_bkd_real_solver` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_full_codes_are_immutable_at_database_level` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_import_conflicting_request_rejected` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_import_idempotent` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_import_unknown_sheet_rolls_back` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_jobs_do_not_conflict` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_legacy_boundary_status_is_normalized_without_mutation` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_optimistic_lock` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_repair_review_confirm_and_export_real_solver` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_request_cancellation_revision` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_request_overlay_preserves_schedule` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_resume_with_pending_requests_still_requires_repair` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_snapshot_roundtrip` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_source_files_unchanged` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_sqlite_settings_and_foreign_keys` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.DatabaseTests.test_stale_job_rejected_before_persistence` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_admin_t_to_shift_and_no_admin_increase` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_boundary_detects_violation` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_cancellation_is_distinct` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_locks_past_and_night_started` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_missing_history_never_filled_off` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_no_new_request_no_changes` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_outside_scope_rejected` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_shift_to_shift_counts_one_cell` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_small_r1_optimum_and_cell_limit` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_special_codes_and_one_cell_accounting` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_two_people_swap_real_solver` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_unknown_is_not_infeasible` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_validator_rejects_hard_violation` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_v50.RepairSolverTests.test_validator_rejects_wrong_score` | [`test_v50.py`](../../tests/test_v50.py) | PASS |
| `test_validator51.Validator51Tests.test_actual_grid` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_actual_training` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_bad_type` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_blank` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_conflicting_training_not_silently_changed` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_duplicate` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_hard_fail_needs_error` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_json_report` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_mapping` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_missing` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_missing_history` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_objective_order_and_flags` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_registry_sources_exist` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_registry_unique` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_soft_not_error` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_source_hash_unchanged` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator51.Validator51Tests.test_unknown_id` | [`test_validator51.py`](../../tests/test_validator51.py) | PASS |
| `test_validator52.Validator52Tests.test_actual` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_admin_cap` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_admin_disabled` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_admin_off_weekday` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_admin_weekend` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_continuity_history` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_cross_month_night` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_daily_override` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_dt_breaks_sequence` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_duplicate_ca_training` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_eligibility` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_empty_shift` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_excess` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_fixed_shift` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_generator` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_invalid_config` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_invalid_preferences` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_missing_cell` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_missing_history` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_night` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_no_leader` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_no_solver_import` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_shift_t` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_staff_missing` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_training_conflict` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_unrequested_training` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_work_chain` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator52.Validator52Tests.test_wrong_nonshift` | [`test_validator52.py`](../../tests/test_validator52.py) | PASS |
| `test_validator53.Validator53Tests.test_actual` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_bad_grid_pending` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_bad_override` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_boundary` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_consecutive_nights` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_exact_eight_hours` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_forbidden_and_zero_rest` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_full_phi_policy` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_generator` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_invalid_policy` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_known_error_even_missing_history` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_missing_history_not_pass` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_night_and_training_same_day` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_no_solver` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_override_actual_hours` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_past_only_not_flagged` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_phi_cross_month` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_phi_overlap` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_phi_overlap_at_zero_min` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_phi_unknown_partial` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_rest_through_off_with_larger_threshold` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_training_after_evening` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_training_before_night` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator53.Validator53Tests.test_user_data_not_mutated` | [`test_validator53.py`](../../tests/test_validator53.py) | PASS |
| `test_validator54.Validator54Tests.test_actual_off_not_reconstructed` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_actual_vector` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_bkd_rest` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_disabled` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_generator` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_holiday_weekend_disjoint` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_json` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_missing_grid` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_missing_history` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_no_preferences` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_no_solver_or_mutation` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_phi_optional` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_preference_warning` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_preference_weight` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_reference_invalid` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_reference_mismatch` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_short_warning` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator54.Validator54Tests.test_target` | [`test_validator54.py`](../../tests/test_validator54.py) | PASS |
| `test_validator55.Validator55Tests.test_bad_code` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_bad_sheet` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_blank` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_cli_export` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_cli_json` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_duplicate_date` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_duplicate_employee` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_excel_date` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_extra_column` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_formula` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_group_mismatch` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_missing_employee` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_no_overwrite` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_numeric_shift` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_readonly` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_roundtrip` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_source_hash_unchanged` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_staff_removed` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_training_not_reconstructed` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_unknown_employee` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator55.Validator55Tests.test_wrong_month` | [`test_validator55.py`](../../tests/test_validator55.py) | PASS |
| `test_validator56.Validator56Tests.test_actual_gate` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_changed_data_no_migration` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_chosen_different_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_cli_flags` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_codes_mismatch_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_engine_gate_before_write` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_exception_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_explicit_policy_incomplete_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_hard_violation_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_keep_old_no_write` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_mismatched_score_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_missing_other_rule_rejects` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_old_48_migration` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_stateless_still_validated` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_strict_rejects_missing_phi` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_validator56.Validator56Tests.test_write_after_gate` | [`test_validator56.py`](../../tests/test_validator56.py) | PASS |
| `test_work_time_toggle.WorkTimeToggleTests.test_only_explicit_false_skips_nonshift_hours` | [`test_work_time_toggle.py`](../../tests/test_work_time_toggle.py) | PASS |
| `test_work_time_toggle.WorkTimeToggleTests.test_pausing_nonshift_hours_keeps_shift_rest_and_transition_checks` | [`test_work_time_toggle.py`](../../tests/test_work_time_toggle.py) | PASS |
| `test_work_time_toggle.WorkTimeToggleTests.test_policy_revalidation_preserves_assignments_and_supports_reenable` | [`test_work_time_toggle.py`](../../tests/test_work_time_toggle.py) | PASS |
| `test_year_balance.YearBalanceTests.test_actual_published_locks_scope_and_zero_change_cap` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_atomic_balance_does_not_downgrade_published_first_month` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_cancelled_before_solving_has_no_candidate` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_cp_ties_never_replace_a_better_downstream_incumbent` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_draft_atomic_api_confirm_keeps_v0_and_reports_year` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_real_search_improves_year_and_preserves_hard_rules` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_stale_group_confirmation_rolls_back_every_month` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearBalanceTests.test_unfixed_cp_window_really_improves_a_valid_baseline` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearMetricsTests.test_full_weekend_crosses_month_and_monday_night` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearMetricsTests.test_incremental_ledger_and_cp_vector_match_independent_counts` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearMetricsTests.test_reporting_and_export_include_admin_with_uniform_columns` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_balance.YearMetricsTests.test_weighted_targets_distinguish_ct_and_contract_credit` | [`test_year_balance.py`](../../tests/test_year_balance.py) | PASS |
| `test_year_clear.ClearYearTests.test_active_job_anywhere_blocks_clear` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_api_preview_and_clear_contract` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_backup_failure_leaves_year_and_revision_unchanged` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_clear_is_idempotent_without_second_backup_or_revision_bump` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_clear_preserves_inputs_immutable_history_neighbors_and_wal_backup` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_completed_jobs_archive_by_actual_results_not_snapshot_only` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_partial_year_keeps_initial_anchor_and_checks_following_year_real_solver` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_planned_schedule_blocks_once_first_night_has_started` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_published_and_started_current_schedules_are_protected` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_real_annual_after_clear_uses_new_inputs_and_confirms_new_baseline` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_rebuilt_year_conflict_with_following_year_does_not_save_partial_results` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_request_contents_and_non_applied_statuses_survive_clear` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_unapproved_draft_cannot_be_confirmed_after_clear` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
| `test_year_clear.ClearYearTests.test_wrong_year_and_stale_preview_are_atomic` | [`test_year_clear.py`](../../tests/test_year_clear.py) | PASS |
