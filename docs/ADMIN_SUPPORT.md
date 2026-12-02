# Quyền hỗ trợ trực ADMIN theo thời gian

## Thao tác

Trong tab **Nhân sự**, dùng khối **Quyền hỗ trợ trực của ADMIN**:

1. Chọn cho phép/không cho phép ở cột mặc định và bấm **Lưu mặc định** của người đó.
2. Dùng **Thêm ngoại lệ** để chọn nhân sự, ngày bắt đầu, ngày kết thúc và quyền trong khoảng ngày đó. Có thể sửa hoặc xóa ngoại lệ.
3. Chọn **Xem quyền riêng tại ngày** để đối chiếu một ngày bất kỳ. Đây là quyền hỗ trợ riêng; nhân sự vẫn phải đáp ứng quyền ca và các quy tắc hiện hành mới thực sự được xếp trực.
4. Sau thay đổi ngắn hạn, chạy REPAIR hoặc CASCADE cho những tháng cần điều chỉnh. Nếu thay đổi dài hạn, dùng REPLAN từ ngày hiệu lực. Khi đã khai báo quyền ADMIN, REPLAN có thể chạy chỉ với ngày hiệu lực và lý do, không cần tạo biến động nhân sự giả.

Ví dụ có 5 ADMIN, bình thường chỉ cho phép 3 người. Đặt mặc định **không cho phép** với 2 người còn lại; thêm cho mỗi người một ngoại lệ **cho phép từ 01/04/2027 đến hết 31/05/2027**:

| Thời gian | Số ADMIN được phép hỗ trợ riêng |
|---|---:|
| Tháng 3 | 3 |
| Tháng 4 | 5 |
| Tháng 5 | 5 |
| Từ 01/06 | 3 |

Hai ADMIN bổ sung vẫn phải có quyền đi ca hợp lệ trong kỳ cần hỗ trợ. Không cần sao chép ngoại lệ cho từng tháng. Chức năng này không tự chạy Solver hoặc phê duyệt lịch.

## Quy tắc xử lý

Ngoại lệ tính **cả ngày đầu và ngày cuối**. Khi không có ngoại lệ hiệu lực, dùng mặc định của nhân sự. Hai khoảng ngày giao nhau cùng quyền được chấp nhận; giao nhau khác quyền bị từ chối, kể cả chỉ giao nhau tại một ngày đầu/cuối. Kiểm tra cả khi thêm và sửa; lỗi không tăng revision hoặc lưu một phần.

Nhân sự không được phép hỗ trợ tại ngày d không được phân công ca 1/2/3 ở ngày d. Nhân sự được phép vẫn phải thỏa chính sách ADMIN chung, quyền ca và mọi hard rules khác. Theo nghiệp vụ hiện có, ADMIN không đi ca 1, không làm ĐĐPT, không trực cuối tuần; ngày lễ và giới hạn hỗ trợ tiếp tục theo cấu hình cũ. Ngoại lệ cá nhân không vượt qua công tắc hỗ trợ ADMIN chung.

Quyền hỗ trợ không phải yêu cầu bắt buộc phải có ca. Giữ nguyên mục tiêu hạn chế tổng huy động ADMIN, không thêm mục tiêu bắt buộc cân số ca hỗ trợ cả năm. Mục tiêu cân hỗ trợ tháng hiện có chỉ đứng sau giảm công vượt và giảm huy động; không được tăng số ca ADMIN chỉ để chia đều.

Nếu chưa có cấu hình riêng, giữ cách cho phép cũ và vẫn chịu quyền ca đã khai báo. Nâng cấp không tự cấp quyền ca cho bất kỳ ai và không tự bật/tắt quyền của người đang có.

Mặc định có phạm vi lâu dài. Nếu chỉ muốn thay đổi từ một ngày tương lai mà giữ quyền ở các ngày trước, hãy dùng ngoại lệ theo khoảng ngày. Thay mặc định có thể tạo cảnh báo với lịch cũ; hệ thống không tự diễn giải đó là yêu cầu sửa quá khứ.

## Lịch đã phê duyệt và hậu kiểm

Khi lưu quyền, hệ thống rà V0 hiện hành, V1 và V2, trả danh sách tháng liên quan và ô đang không phù hợp. Cảnh báo chỉ thông báo xung đột, **không sửa ô lịch, thay con trỏ phiên bản hay tạo REPLAN revision**. V1 đã phê duyệt và V2 hiện hành cần người quản lý xử lý theo quy trình điều chỉnh lịch hiện có.

Đổi ca trên V2 kiểm tra quyền ADMIN hiện tại, kể cả khi snapshot phê duyệt cũ từng cho phép. Vì vậy không thể dùng quyền cũ trong snapshot để thêm một ca cho ADMIN vừa bị thu hồi quyền. Nếu lịch hiện hành đã có ca vi phạm, bảng cảnh báo giữ thông tin để người quản lý xử lý.

Lần chạy Solver mới chụp quyền mặc định và ngoại lệ liên quan vào input snapshot hiện có. Snapshot và lịch cũ giữ nguyên cho hậu kiểm/xuất phiên bản. REPAIR, CASCADE, FRESH, ANNUAL và REPLAN cùng dùng hàm quyền ADMIN theo ngày, được Validator kiểm tra lại. Sau khi thay quyền, các kết quả Solver theo revision đầu vào cũ phải chạy lại trước khi áp dụng.

## Lưu trữ và API

Migration `0008` chỉ thêm hai bảng cấu hình:

- `admin_support_defaults`: một dòng cho mỗi nhân sự đã khai báo mặc định.
- `admin_support_exceptions`: những khoảng ngày ngoại lệ thực sự phát sinh.

Không thêm cột theo tháng, không tạo các cấu hình tháng sao chép. Rule profile tháng không lưu bản cấu hình quyền cá nhân; đầu vào được đọc từ nguồn chung, còn snapshot bất biến lưu thông tin đã dùng để hậu kiểm. Lịch sử thêm/sửa/xóa được ghi trong audit log hiện có. Không thêm bảng cân bằng số ca ADMIN hoặc thống kê tính sẵn.

API dùng revision toàn workspace hiện có để kiểm soát cập nhật đồng thời:

- `GET /api/admin-support?day=YYYY-MM-DD`
- `PUT /api/employees/{employee_id}/admin-support`
- `POST /api/admin-support/exceptions`
- `PUT /api/admin-support/exceptions/{id}`
- `DELETE /api/admin-support/exceptions/{id}`

## Kiểm thử

`tests/test_admin_support.py` kiểm tra số ADMIN 3 → 5 → 3 qua các tháng; ngày đầu/cuối/sau hiệu lực; ngoại lệ tắt quyền rồi trở về mặc định; chồng lấn; API thêm/sửa/xóa và stale revision; CP-SAT và Validator; bảo toàn V1/V2 và snapshot; đổi ca; chạy REPAIR, CASCADE và REPLAN chỉ do thay quyền.

`AdminSupportSettings.test.ts` kiểm tra mặc định, khoảng ngày, cảnh báo và thao tác lúc đang lưu. `scripts/seed_admin_support_e2e.py` và `scripts/e2e_admin_support.cjs` thử trên CSDL riêng gồm 5 ADMIN, có V1/V2 đã phê duyệt; không dùng CSDL thật. Kết quả nằm ở `artifacts/admin-support-*.txt/json`.

Kết quả triển khai: 12/12 kiểm thử riêng, 20/20 kiểm thử giao diện và luồng trình duyệt qua. Bộ hồi quy chạy 547 kiểm thử, 546 qua; kiểm thử cũ `test_repair_counts_root_and_future_and_respects_change_limit` nhận 4 ô thay đổi thay vì 2. Đã tái hiện cùng lỗi trên bản gốc `abbf7fc` trước chức năng này và trên bản mới; không sửa nghiệp vụ cân bằng CASCADE hoặc nới assertion để làm xanh bộ kiểm thử.
