# REPLAN — điều chỉnh kế hoạch năm

## Thao tác

Vào **Kế hoạch năm**, chọn kế hoạch đã xác nhận V0, mở **Khai báo REPLAN**.

1. Chọn ngày hiệu lực, lý do và ngân sách. Khai báo từng ID và nhóm mới: SHIFT, ADMIN hoặc rút khỏi lịch; chọn quyền ca và ĐĐPT. Nhân sự mới có ID chưa tồn tại cần tên và lịch sử trước tháng hiệu lực (6 ngày với cấu hình hiện tại, cũ nhất trước). Ngày hiệu lực phải thuộc kế hoạch và không nằm trong quá khứ.
2. Có thể thay định biên từng ca từ ngày hiệu lực, để trống để giữ nguyên. Không được giảm dưới mức tối thiểu nghiệp vụ đang cấu hình.
3. **Xem phạm vi**, rồi **Chạy REPLAN**. Chương trình tạo job và snapshot thử; chưa tạo revision V0 chính thức, chưa thêm nhân sự mới vào danh mục chính thức, chưa áp dụng thay đổi nhân sự/định biên.
4. Xem từng tháng: ô đổi có viền cam và mã cũ, có bộ lọc chỉ ô đổi. Dưới lịch có đủ 9 hàng kiểm tra định biên, ĐĐPT và gối ca. Danh sách thay đổi phân biệt ô bắt buộc đổi vì mã cũ không còn hợp quyền/vai trò và ô phân bổ bổ sung.
5. Xem bảng năm trước/sau theo tổng công, tổng ca, loại ca, cuối tuần và lễ, số ngày tham gia SHIFT và trọng số khả dụng. Công vượt và ca ADMIN hiển thị riêng.
6. **Xác nhận áp dụng REPLAN** tạo V0-Rn mới, hoặc **Hủy kết quả** để bỏ bản thử. Trong **Lịch sử kế hoạch năm**, chọn revision, chọn revision để đối chiếu và tải Excel toàn năm.

Nếu đã có V1/V2 được chốt, REPLAN chỉ thay **V0 kế hoạch**. V1, V2 và con trỏ lịch chính thức đó giữ nguyên. Nó không tự áp dụng việc nghỉ/chuyển nhóm vào V2 đang vận hành; quản lý xử lý lịch nghiệp vụ bằng luồng V1/V2 riêng khi cần. Nếu V1 đang trong quy trình mở lại, hoàn tất quy trình đó trước khi REPLAN.

## Nguồn dữ liệu và giữ lịch

- Nền tối ưu và nền đối chiếu: V0 hiện hành của từng tháng.
- Các tháng trước phạm vi: V1 đã duyệt dùng cho tích lũy; phần kế hoạch chưa thực hiện/chưa chốt dùng V0. V2 không đưa vào bộ đếm công bằng năm.
- Đuôi hard rules: loader hiện hành lấy 5 ngày V2 của tháng trước, ngày E05 cũ hơn lấy V1. Đây là snapshot đầu vào; thao tác đổi ca sau khi chạy làm revision đầu vào thay đổi và chặn áp dụng kết quả cũ.
- Giữa tháng: giữ phần trước ngày hiệu lực theo lịch trực đang áp dụng, dùng chính phần này làm điều kiện biên. Với tháng đã duyệt, bộ đếm công bằng thay phần quá khứ này bằng V1; không đếm lại từ V2.
- Ô khóa, ca/ngày đã bắt đầu và biên tháng sau đang áp dụng được kiểm tra bởi bộ kiểm tra độc lập có sẵn. Bản V0 lịch sử, mọi V1 đã duyệt và V2 đều không bị ghi đè.
- Quy đổi 1/2/3/CT/DT/T, công chuẩn tháng và công vượt giữ nguyên. Không chia giảm công chuẩn vì đổi nhóm giữa tháng. Riêng **mục tiêu công bằng** tính theo số ngày tham gia SHIFT, ngày khả dụng, quyền từng loại ca và tỷ lệ công chuẩn như cơ chế cân năm hiện có.

## Thuật toán và thứ tự mục tiêu

Không chạy FRESH trong REPLAN. Tận dụng trực tiếp:

1. REPAIR từng tháng, truyền đuôi tháng trước, tạo một nghiệm khởi đầu ít thay đổi khi V0 cũ không còn hợp lệ.
2. Year Balance trên các tháng cần sửa và lịch sử V1 đã khóa: trao đổi ca, khối ngày và các cửa sổ CP hiện có. Với trường hợp giữa tháng có prefix V1/V2 khác nhau, dùng thẳng bộ mục tiêu liên kết để tránh đưa prefix V2 vào heuristic cân bằng.
3. Mô hình liên kết CASCADE, khởi tạo bằng nghiệm đã kiểm tra. REPLAN chỉ cung cấp adapter cho mục tiêu; dùng chung bộ dựng hard rules, vòng giải CP-SAT, hint, hủy và kiểm tra kết quả của CASCADE. Các biến soft đang tắt không được dựng trong trường hợp toàn bộ soft tháng đều tắt.

Các tầng được tối ưu tuần tự; khóa giá trị đạt được của tầng trước:

1. Công vượt của phần có tham gia SHIFT.
2. Huy động ADMIN.
3. Cân tổng ca năm, rồi tổng công trong thời gian SHIFT.
4. Cân từng loại ca, ca cuối tuần và ca lễ theo quyền và thời gian khả dụng.
5. Các chỉ tiêu E01–E06 hiện có, chỉ xét mục tiêu đang bật: phân bố loại ca, ca đêm, nghỉ, luân phiên và nguyện vọng.
6. Tổng ô đổi so với V0; số người khác bị ảnh hưởng; tổng chi phí ưu tiên giữ tháng gần (`13 - tháng`).

Với mỗi chỉ tiêu, trọng số người i là `w[i]`, tổng trọng số `W`, số ca/công người đó là `c[i]`, tổng là `C`. Tối ưu lần lượt **max |W*c[i] - w[i]*C|**, rồi **tổng |W*c[i] - w[i]*C|**. Trọng số lấy từ ngày tham gia SHIFT, loại ngày và quyền ca; các ngày CT/DT/BKD/OFF bắt buộc được trừ khỏi khả dụng ca. Người chỉ tham gia một phần năm không bị so tổng thô với người trực cả năm. Không tách ĐĐPT thành nhóm riêng trái chính sách hiện tại.

Giữ nghiệm tốt nhất đã kiểm tra khi một nghiệm CP hòa tầng trên nhưng làm xấu tầng dưới. Hết ngân sách vẫn có thể trả nghiệm khả thi đã biết; không khẳng định tối ưu toàn cục hoặc đã hoàn tất mọi tầng. INFEASIBLE/UNKNOWN/STALE không thay lịch chính thức. Mục tiêu ổn định đặt sau nguồn lực và công bằng để tránh dồn công vào vài người chỉ nhằm giảm số ô đổi.

## Lưu trữ

Migration `0006` chỉ thêm bảng `annual_revisions` và trigger bất biến. Mỗi revision lưu kế hoạch, số Rn, revision nguồn, job, ngày hiệu lực, lý do, thời điểm và manifest `{month_id: version_id}` đủ các tháng trong kế hoạch. Các tháng không đổi dùng chung tham chiếu bản kỹ thuật cũ. Không sao chép lại lịch các tháng cũ và không lưu riêng bảng tổng hợp công bằng.

R0 được tạo cùng lần xác nhận V0 ban đầu. Kế hoạch cũ chưa có R0 được trình bày dưới dạng tham chiếu chỉ đọc; khi xác nhận REPLAN lần đầu, R0 và R1 được ghi cùng transaction. Clear/lập lại năm giữ lịch sử cũ và ghi revision kế tiếp khi xác nhận kế hoạch mới.

Job thử dùng snapshot hiện có và giữ lưới ứng viên tạm trong `solver_runs.result`. Khi áp dụng, tạo bản kỹ thuật PLANNED cho các tháng được REPLAN và thay lưới tạm bằng tham chiếu version. Tạo revision, cập nhật `baseline_version_id`/V0, áp dụng cấu hình nhân sự/định biên tương lai và audit nằm trong **cùng transaction**. Không đổi V1/V2. Kiểm tra revision đầu vào và manifest nguồn trước khi ghi; chốt lặp lại idempotent. Lỗi ghi bất kỳ khiến toàn bộ transaction rollback.

Source manifest của lõi được cập nhật cho phần mở rộng vai trò theo ngày; các bộ hash lịch sử giữ nguyên. Kiểm thử xác nhận checkpoint legacy chỉ được kế thừa khi dữ liệu hard không đổi; thêm `staff_changes` làm mất khả năng kế thừa chứng minh cũ.

## API

| Phương thức | Đường dẫn dưới `/api/annual-plans/{id}` | Công dụng |
|---|---|---|
| POST | `/replan-preview` | Kiểm tra khai báo/phạm vi, không ghi lịch |
| POST | `/replan` | Tạo job REPLAN thử |
| GET | `/replan/{job_id}` | So sánh, thống kê tính lại, lưới và 9 hàng check |
| POST | `/replan/{job_id}/confirm` | `{revision}` — áp dụng V0 nguyên tử |
| POST | `/replan/{job_id}/discard` | Bỏ kết quả chưa áp dụng |
| GET | `/revisions` | Lịch sử manifest |
| GET | `/revisions/{n}?compare_to={m}` | Xem/so sánh hai revision |
| GET | `/revisions/{n}/export` | Xuất Excel toàn revision |

## Kiểm chứng và phép đo

Các kiểm thử thực sự chạy CP trên SQLite riêng: rút người, thêm người giữa tháng và REPLAN tiếp lần nữa, mất ĐĐPT, thiếu nhân lực, tăng định biên giữa tháng, SHIFT → ADMIN với giờ T rõ ràng, stale, rollback, bảo toàn V0/V1/V2, nguồn V1 khác đuôi V2 và vô hiệu hóa proof legacy khi có biến động hard. Component test và browser E2E đi qua preview → chạy → so sánh có highlight/9 hàng check → xác nhận → lịch sử R0/R1 → Excel.

Lượt hồi quy toàn bộ: 517 test, 516 đạt; test `test_cascade.CascadeIntegrationTests.test_repair_counts_root_and_future_and_respects_change_limit` kỳ vọng tháng sau đổi đúng 2 ô nhưng nhận 4 ô. Đã chạy lại đúng test trên worktree commit **fe95e90** trước REPLAN và tái hiện cùng `4 != 2` (14,590 giây). Không sửa test hoặc đổi chính sách cân Repair để ép số đếm này. Bộ REPLAN sau kiểm tra tích hợp thêm gồm **12 test đạt**, trong đó có REPAIR tháng sau khi thêm nhân sự và so sánh revision khác danh sách người. Frontend **15 test đạt**, TypeScript/build đạt; browser không có JavaScript error. Không coi toàn bộ hồi quy là đã xanh.

Chạy `python -m scripts.benchmark_replan` để so sánh trên cùng một biến động tháng 7–12/2028, cùng ngân sách 60 giây. Fixture công khai: 18 người SHIFT chia ba nhóm chỉ được một loại ca, rút người ca sáng số 7; giới hạn **3 ca đêm là cấu hình kiểm thử**, không sửa quy tắc sản xuất 2 ca đêm.

| Chỉ tiêu | REPLAN | FRESH phần năm còn lại |
|---|---:|---:|
| Thời gian đo | 23,935 giây | 2,959 giây |
| Tổng ô đổi | 296 | 1.630 |
| Ô trực tiếp do rút người | 91 | 91 |
| Các ô đổi khác | 205 | 1.539 |
| Công vượt | 0 | 0 |
| Huy động ADMIN | 0 | 0 |
| Người có ít nhất một ô đổi | 18 | 18 |
| Tầng max lệch tổng ca năm có trọng số | 231 | 248 |

REPLAN giảm khoảng 82% ô đổi và cải thiện tầng ưu tiên tổng ca trong phép thử này. Nó không thắng mọi chỉ tiêu: ví dụ max lệch ca đêm 30 so với 12, do tầng tổng ca đứng trước loại ca. Không suy rộng thành luôn nhanh hơn FRESH hoặc luôn ít người bị ảnh hưởng hơn. Kết quả chi tiết lưu trong `artifacts/replan-benchmark.json`; chạy lại có thể khác do CP đa luồng và ngân sách thời gian. FRESH chỉ dùng để đo đối chứng, không được dùng trong luồng REPLAN.
