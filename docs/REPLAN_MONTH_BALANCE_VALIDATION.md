# Kiểm chứng cân bằng REPLAN — 03/12/2026

Phạm vi sửa: thêm cân tổng công/tổng ca từng tháng, cải thiện việc sử dụng thời gian giải và giữ nghiệm hợp lệ khi một tầng hết thời gian. Tái sử dụng CP-SAT/CASCADE và chuyển/đổi ca YEAR BALANCE; không thêm Solver, migration, bảng hoặc bản sao cấu hình tháng.

## Chạy lại trường hợp thực tế

Đọc snapshot của lần REPLAN thử ngày hiệu lực 01/03/2027 (một SHIFT chuyển ADMIN, vẫn giữ quyền hỗ trợ ca 2/3). Chạy thuần trong bộ nhớ, CSDL thực mở read-only. Đối chiếu với kết quả thử cũ trên cùng đầu vào; không xác nhận áp dụng vào lịch thật.

| Chỉ tiêu | Kết quả thử cũ | Sau sửa |
|---|---:|---:|
| Công năm của 15 người còn SHIFT cả năm | 143–223 | 218–219 |
| Chênh số ca lớn nhất trong một tháng | 22 | 2 |
| Công vượt theo chuẩn tháng | 8 | 0 |
| Tổng ca huy động ADMIN | 505 | 0 |
| Ô thay đổi so V0 hiện hành | 2.698 | 931 |
| Thời gian | 118,356 giây | 120,709 giây |

Ngân sách đặt 120 giây; thời gian đo bao gồm dựng mô hình và kiểm tra độc lập. Sau sửa, từng tháng có khoảng 17–20 ca/người tùy tháng; tháng 9 là 18 ca/người. Validator kiểm tra lại toàn bộ các tháng và biên: 0 lỗi hard rule, 0 mục hard rule chưa kiểm tra. Đây là nghiệm FEASIBLE, chưa có chứng nhận tối ưu toàn năm; số liệu này không bảo đảm mọi bộ đầu vào đều có thể đạt chênh 1–2 ca hoặc không dùng ADMIN.

## Kiểm thử tự động

`tests/test_replan_balance.py` kiểm tra độc lập điểm CP và bộ đếm nhanh: cân năm không che lệch tháng; CT/ĐT tính công nhưng giảm khả năng nhận ca; cửa sổ có phần năm cố định; quyền ADMIN và định mức phút tùy chỉnh; nhiệm vụ thêm giờ không đếm trùng; V1 làm ledger riêng với lịch vật lý; hai biên chất lượng cố định; UNKNOWN giữ nghiệm hợp lệ, không nhận chứng minh tối ưu giả.

Các integration test REPLAN hiện có kiểm tra rút/thêm SHIFT, chuyển ADMIN, mất ĐĐPT, thiếu người, nhiều revision, giữ lịch trước hiệu lực, bảo toàn V0 cũ và V1/V2, transaction rollback và từ chối đầu vào thay đổi. E2E trình duyệt kiểm tra khai báo, preview, bảng cân tháng, cột tăng/giảm, chạy thử không tạo revision, highlight, chín dòng kiểm tra nghiệp vụ, xác nhận, lịch sử/so sánh R0 và xuất Excel trên CSDL fixture.

Đã chạy 587 test backend: 586 đạt trong lần tổng; một test CASCADE bị từ chối `STALE: source` vì còn chỉnh mã khi test đang chạy. Chạy lại riêng test đó sau khi ổn định mã: đạt. Bộ 8 test cân REPLAN được chạy lại trên mã cuối: đạt toàn bộ. Frontend: 22/22 test, typecheck và build đạt; E2E REPLAN đạt; kiểm tra CSDL fixture/schema sạch và đồ thị import không có chu trình.

Log và kết quả đo riêng tư được giữ trong `artifacts/replan-qa/` của worktree kiểm thử; không đưa dữ liệu nhân sự hoặc CSDL thực lên Git.

## Sử dụng

Tải lại trang, vào Kế hoạch năm → REPLAN, khai báo ngày hiệu lực/biến động rồi chạy lại. Xem bảng cân từng tháng, công năm, công vượt, ADMIN và các ô đổi trước khi xác nhận. Kết quả thử tạo bằng mã cũ phải chạy lại vì dấu vân tay mã nguồn đã thay đổi. Việc cập nhật mã không tự thay lịch V0/V1/V2 đang áp dụng.
