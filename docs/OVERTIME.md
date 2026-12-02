# Thêm giờ và cân bằng công quy đổi

## Sử dụng

1. Mở **Cấu hình → Thêm giờ và công quy đổi**, bật chức năng và lưu. Mặc định chức năng tắt; định mức điền sẵn: ca 1 là 45 phút, ca 2 và 3 là 30 phút, 480 phút bằng một công. Có thể sửa cả bốn định mức.
2. Trong **Thêm giờ**, chọn nhân sự, ngày, nội dung và tổng giờ/phút. **Lưu nháp** chưa cộng công. Người xác nhận kiểm tra số giờ hợp lệ rồi chọn **Xác nhận hợp lệ**.
3. Chạy lập tháng/REPAIR, YEAR BALANCE hoặc REPLAN để xét công quy đổi. Xem bảng trước/sau rồi xác nhận phương án theo luồng hiện có. Việc nhập/xác nhận thêm giờ không tự chạy Solver hoặc thay ô lịch.
4. Nếu cần phân bổ lại phần lớn kế hoạch còn lại, mở REPLAN, nhập ngày hiệu lực và lý do. Khi công quy đổi đã bật, không bắt buộc có biến động nhân sự/định biên. Chỉ xác nhận kết quả mới tạo revision V0 chính thức.

Không cần xóa hoặc lập lại cả năm chỉ để ghi nhận thêm giờ. Không tự bật chức năng trên CSDL đang dùng khi nâng cấp.

## Công thức và trách nhiệm xác nhận

Gọi `D` là phút/công và `a1, a2, a3` là định mức phút/ca:

```
Công cơ bản SHIFT = ca 1 + ca 2 + ca 3 + CT + ĐT
Phút quy đổi = D × công cơ bản
             + a1 × ca 1 + a2 × ca 2 + a3 × ca 3
             + phút nhiệm vụ ngoài ca đã xác nhận
Công quy đổi = phút quy đổi / D
```

Công chuẩn, cách tính công cơ bản và giới hạn công vượt cũ giữ nguyên. Công quy đổi là thước đo cân bằng nghĩa vụ; không tự cộng nó vào chính sách công vượt. Ví dụ 80 giờ ngoài ca tương đương 10 công khi D = 480, nhưng không đồng nghĩa xóa ngay 10 ca ở tháng kế tiếp.

Theo yêu cầu nghiệp vụ, định mức tự động không được gán vị trí trước/sau ca. Nhiệm vụ ngoài ca không có giờ bắt đầu/kết thúc và không có thuật toán kiểm tra khoảng thời gian giao nhau. Người xác nhận chịu trách nhiệm không khai trùng với công ca, CT/ĐT hoặc định mức tự động. Hệ thống ghi người xác nhận, thời điểm và lịch sử sửa; đây là tên khai báo nội bộ theo cơ chế hiện tại, không phải tài khoản xác thực mới.

Sửa khoản đã xác nhận đưa khoản đó về nháp, cần xác nhận lại. Hủy khoản loại công đó khỏi các lần tối ưu sau. Snapshot của lần chạy cũ không đổi.

## Nguồn số liệu và mục tiêu

Một lần chạy chụp cấu hình và các khoản đã xác nhận trong năm vào input snapshot. Các bản ghi được khử trùng theo ID, chỉ cộng mỗi khoản một lần:

| Thành phần | Nguồn |
|---|---|
| Tháng trước đã chốt | V1 được phê duyệt |
| Phần đang tối ưu | Biến quyết định của Solver |
| Kế hoạch phần còn lại | V0 revision hiện hành |
| Nhiệm vụ ngoài ca | Khoản đã xác nhận tại thời điểm chụp đầu vào |
| Điều kiện biên hard rules | Lịch trực hiện hành, gồm V2 khi có |

V2 không đóng góp vào công quy đổi công bằng năm. Tháng quá khứ chưa có V1 được phê duyệt không được tự suy diễn thành công đã ghi nhận. Báo cáo dự báo năm liệt kê các tháng dùng V1 và V0 để đối chiếu.

Với nhân sự i, `Mi` là phút quy đổi dự báo và `wi` là trọng số nghĩa vụ theo số ngày tham gia SHIFT, có xét tỷ lệ công mục tiêu/công chuẩn. Độ lệch tối ưu dùng số nguyên:

```
di = |sum(w) × Mi - wi × sum(M)|
```

Tối ưu lần lượt độ lệch lớn nhất rồi tổng độ lệch. Không chia hoặc làm tròn công trong mô hình. Nhân sự trực một phần năm có trọng số tương ứng; không bị ép bằng tổng công của người trực cả năm.

YEAR BALANCE/REPLAN giữ ưu tiên nguồn lực: công vượt cơ bản → ADMIN → công quy đổi năm → các mục tiêu ca/nghỉ hiện có → ổn định lịch. Nghĩa vụ ca, loại ca, cuối tuần/lễ được hiệu chỉnh bằng phần nghĩa vụ còn lại sau nhiệm vụ ngoài ca và CT/ĐT; không tiếp tục ép mọi người có cùng số ca bất kể công ngoài ca. Định biên không giảm: ca chuyển khỏi người đã gánh nhiều công vẫn phải có người đủ điều kiện nhận.

REPAIR giữ chiến lược sửa ổn định trước, sau đó cân công trong giới hạn bổ sung hiện có **0–2 ô**; không tăng nguồn lực hoặc tạo nghỉ ngắn mới để mua cải thiện công bằng. Lập mới từng tháng khi bật công quy đổi cũng dành ngân sách cho bước cân cuốn chiếu có giới hạn này. Bù lớn dùng YEAR BALANCE/REPLAN. Hard rules, lịch đã chốt, ngày đã bắt đầu và ô khóa vẫn được bảo vệ theo luồng tương ứng.

YEAR BALANCE dùng các cửa sổ tháng theo cấu hình hiện có, tách tháng V1 cố định khỏi tháng được sửa. Phần tính công lấy V1; phần kiểm tra gối ca lấy biên thực tế. Tận dụng CP-SAT, CASCADE, REPAIR và biểu thức YEAR BALANCE hiện có, không thêm bộ giải độc lập. Kết quả là nghiệm khả thi tốt nhất tìm được trong ngân sách, không khẳng định cân tuyệt đối hoặc tối ưu toàn cục.

Nếu xác nhận muộn, khoản thêm giờ được đưa vào lần chạy tiếp theo. Không sửa ngược lịch đã phê duyệt. Đổi định mức áp dụng vào lần tính tiếp theo; xuất phiên bản lịch cũ dùng đúng định mức và dữ liệu đã chụp trong snapshot của phiên bản đó.

## Thống kê, lưu trữ và hậu kiểm

Thống kê tháng/năm có công cơ bản, phút thêm giờ ca, phút ngoài ca, công thêm giờ, tổng công quy đổi, phần đã ghi nhận, phần dự kiến còn lại, dự báo cuối năm và mục tiêu/chênh lệch. Công chuẩn hiển thị riêng. Tab Thêm giờ lọc theo người/tháng/năm, có tổng hợp các khoản xác nhận và xuất Excel. Xuất phiên bản lịch có sheet **Cong quy doi** khi snapshot đã bật chức năng.

Migration `0007` chỉ thêm ba bảng: `overtime_policy`, `overtime_entries`, `overtime_revisions`. Lưu phút nguyên và lịch sử đầu vào; không thêm bảng tổng công hoặc thống kê năm. Lịch sử chỉnh sửa chỉ thêm mới, hủy thay cho xóa vật lý. Dùng revision hiện tại để ngăn ghi đè dữ liệu đã thay đổi.

Không đổi cấu trúc V0/V1/V2 hoặc cơ chế revision REPLAN. Tham chiếu phiên bản/snapshot hiện có được dùng để tái tạo sổ công; không lưu thêm lưới lịch hoặc tổng công vào bảng mới. Báo cáo kết quả Solver hiện có vẫn lưu các điểm/kiểm tra phục vụ duyệt.

## Kiểm chứng

`tests/test_overtime.py` kiểm tra định mức mặc định/tùy chỉnh, phút nguyên CP-SAT so với bộ đếm độc lập, khử trùng khoản, giảm nghĩa vụ sau thêm giờ, khai báo muộn, V2 không đổi công năm, xuất Excel theo snapshot, lập tháng, lập năm và xác nhận, YEAR BALANCE tách V1/V2, REPLAN chỉ do công quy đổi và chế độ tắt.

`frontend/src/components/OvertimePage.test.ts` kiểm tra nhập giờ/phút và không có trường giờ bắt đầu/kết thúc. `scripts/e2e_overtime.cjs` chạy toàn luồng trên CSDL thử riêng: cấu hình → nháp → xác nhận → REPAIR → xem kết quả → sửa/hủy → lịch sử → Excel. Kết quả kiểm thử ghi trong `artifacts/overtime-*.txt/json`.
