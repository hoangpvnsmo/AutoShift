# Luồng nghiệp vụ

## Nguồn lịch theo từng việc

| Việc | Nguồn |
|---|---|
| Kế hoạch nền V0 | `planning_months.baseline_version_id` |
| V1 nháp đang chọn | `business_schedules.v1_id`, chưa có `approved_at` |
| Bản công bố dự kiến | `v1_publications.version_id`, tham chiếu bất biến |
| V1 đã chốt | `business_schedules.v1_id` cùng `approved_at` |
| V2 hiện hành | `operational_assignments`; chỉ hoạt động sau chốt V1 |
| REPAIR | V1 nháp hiện hành hoặc V0/nguồn áp dụng phù hợp; V0 REPLAN mới được ưu tiên khi draft cũ hơn |
| Biên hard rules | V2 đã chốt của tháng trước; nếu chưa có, V1/nguồn áp dụng được chỉ rõ |
| Cân bằng năm | V1 đã chốt + V0 cho phần chưa chốt; không dùng V2 |
| Xem/xuất lịch sử | Cells và snapshot của đúng phiên bản/revision |

`current_version_id` là lịch kỹ thuật đã áp dụng, khác con trỏ V1 nháp. Nó không phải bản sao V1. `v0_id` trong API là thuộc tính dẫn xuất, không còn cột/con trỏ lưu riêng.

## Tạo kế hoạch năm

```mermaid
flowchart TD
 A[Chọn tháng nguồn có đủ lịch sử] --> B[Tạo đầu vào các tháng liên tiếp]
 B --> C[Khai báo giả định / nhân sự / lễ / yêu cầu / nhu cầu]
 C --> D[ANNUAL: giải lần lượt từng tháng]
 D --> E[Truyền lịch sử và kiểm tra biên]
 E --> F[Cân năm trong phần ngân sách còn lại]
 F --> G[Validator kiểm tra cả gói]
 G --> H[Bản nháp của mọi tháng]
 H --> I[Người quản lý xem và duyệt cả V0]
 I --> J[Transaction: khóa nền và tạo V0-R0]
```

“Tạo kế hoạch 12 tháng” chỉ tạo dữ liệu đầu vào. “Lập lịch năm” thực sự chạy Solver. Dữ liệu tương lai phải được xác nhận hoặc ghi giả định rõ ràng; không tự xem tháng thiếu là OFF. Duyệt từng thành viên ANNUAL qua API phiên bản chung bị từ chối.

## Lịch tháng, công bố và chốt

```mermaid
stateDiagram-v2
 [*] --> V0: xác nhận kế hoạch nền
 V0 --> V1_nhap: lập tháng / REPAIR
 V1_nhap --> V1_nhap: sửa yêu cầu, REPAIR, tạo bản con
 V1_nhap --> V1_cong_bo: công bố dự kiến
 V1_cong_bo --> V1_nhap: tiếp tục REPAIR
 V1_nhap --> V1_chot: chốt với hard rules hợp lệ
 V1_cong_bo --> V1_chot: chốt bản hiện hành
 V1_chot --> V2: tạo lịch vận hành nguyên tử
 V2 --> V2: đổi ca có kiểm tra và nhật ký
 V2 --> Mo_lai: xác nhận qua nút Lập V1 / REPAIR
 Mo_lai --> V1_nhap: bản con từ V1 chốt gần nhất
 V1_chot --> V2: chốt lại thay toàn bộ V2
```

Công bố dự kiến không tạo V2 và không khóa quyền REPAIR. Có thể công bố lại; bản công bố cũ vẫn xem/xuất được. Chốt V1 mới là mốc chính thức. Mở lại dùng nút hiện có, có bước xác nhận cụ thể vì lần chốt lại sẽ thay toàn bộ V2. V1/V2 cũ và swap log được lưu để hậu kiểm, không tự trộn các đổi ca cũ vào V2 mới.

## REPAIR và CASCADE

```mermaid
flowchart TD
 A[Thêm / sửa / hủy yêu cầu] --> B[Overlay đầu vào, lịch áp dụng giữ nguyên]
 B --> C[Chọn baseline, as_of, phạm vi và khóa]
 C --> D[Thử vùng nhỏ quanh thay đổi]
 D --> E{Có nghiệm hợp lệ?}
 E -- Không --> F[Mở rộng ngày / tháng nếu đã cho phép]
 F --> D
 E -- Có --> G[Giảm xáo trộn R1-R8]
 G --> H[Cân ca trong quota bổ sung nếu bật]
 H --> I[Kiểm tra độc lập từng tháng và biên]
 I --> J[So sánh bản nháp]
 J --> K[Duyệt cả gói hoặc bỏ kết quả]
```

Ô khóa, ngày đã thực hiện và ca đã bắt đầu không được sửa. Ca 1 theo ngày ghi lịch có thể bắt đầu tối hôm trước; không suy từ số ngày trên bảng ra thời điểm bắt đầu. Yêu cầu mới mâu thuẫn ô đã khóa được báo tên/ngày/mã, không âm thầm bỏ yêu cầu.

FAST dừng ở vùng khả thi nhỏ; OPTIMAL tiếp tục tìm trên vùng cho phép. Chỉ có chứng minh R1 khi Solver chứng minh đúng phạm vi, hoặc R1 = 0 đạt cận dưới. CASCADE bảo vệ tháng trước và kiểm tra tháng kế tiếp giữ nguyên; nếu không có gói hợp lệ thì không lưu/áp dụng một phần.

## YEAR BALANCE

Giữ phần đã chốt/thực tế và khóa. Tính tích lũy cả năm, đặt mục tiêu theo ngày khả dụng và công chuẩn, rồi điều chỉnh phần còn được sửa. Dùng trao đổi ca nhanh và vùng CP có giới hạn; khi bật thêm giờ, dùng bộ đếm công quy đổi và adapter CP/CASCADE hiện có. Không lập mới bằng một lõi khác.

V1 là ledger; V2 chỉ cung cấp đuôi hard rules của phần đã chốt. Nguyên tắc này áp dụng cả khi tắt thêm giờ. Kết quả là bản nháp của cả gói, không tự chốt lịch tháng và không thay V0 gốc.

## REPLAN dài hạn

```mermaid
flowchart TD
 A[Nhân sự / quyền / định biên thay đổi dài hạn] --> B[Ngày hiệu lực và lý do]
 B --> C[Preview phạm vi, giữ quá khứ và V1/V2]
 C --> D[V0 hiện hành làm nền; V1 làm ledger]
 D --> E[Đuôi V2 trước hiệu lực làm biên]
 E --> F[CASCADE + YEAR BALANCE: cân năm và từng tháng]
 F --> G[Chạy thử, so trước/sau và ô bắt buộc/phụ thêm]
 G --> H{Xác nhận áp dụng?}
 H -- Không --> I[Không tạo revision chính thức]
 H -- Có --> J[Transaction: lưu versions mới và toàn bộ bản đồ năm]
 J --> K[Tạo Rn, giữ Rn-1, chuyển V0 hiện hành]
```

Revision lưu đầy đủ tham chiếu lịch của mọi tháng; tháng không đổi dùng lại version bất biến. Không sao chép cells/snapshot đã có, không lưu thống kê có thể tính lại. Mỗi revision ghi nguồn, run, ngày thực hiện, ngày hiệu lực và lý do. Nhiều REPLAN trong năm tạo chuỗi revision, không sửa R0/R1 cũ.

## Đổi ca V2

```mermaid
flowchart LR
 A[Sửa mã trực tiếp trên ô V2] --> B[Tự kiểm tra có debounce]
 B --> C{Định biên, ĐĐPT, quyền, nối ca, chuỗi, nghỉ hợp lệ?}
 C -- Không --> D[Hiện lỗi và chặn lưu]
 C -- Có --> E[Lưu transaction: V2 + revision + swap log]
 E --> F[Đánh dấu tháng sau cần kiểm tra biên]
```

Không bắt người dùng bấm kiểm tra hoặc nhập lý do trong luồng đổi trực tiếp. Chỉ áp dụng khi đủ hard rules của luồng; hoàn tác cũng phải kiểm tra lại. V0 và V1 không đổi; công bằng năm không bị nhiễm bởi đổi ca V2.

## Quyền ADMIN và thêm giờ

```mermaid
flowchart TD
 A[Quyền ADMIN mặc định] --> C[Resolver theo ngày]
 B[Ngoại lệ từ ngày đến ngày] --> C
 C --> D[Ngày trong ngoại lệ: ưu tiên ngoại lệ]
 C --> E[Ngoài ngoại lệ: quay về mặc định]
 D --> F[Solver / Validator / đổi ca]
 E --> F
 F --> G[Quyền cho phép không bắt buộc huy động]
 F --> H[Phát hiện xung đột lịch đã có, không sửa tự động]
```

Ngoại lệ gồm cả ngày bắt đầu/kết thúc; không cho ngoại lệ chồng lấn mâu thuẫn. Chưa khai báo mặc định thì giữ quyền cũ (`true`), vẫn bị giới hạn quyền ca và chính sách ADMIN chung. Thay đổi ngắn hạn dùng REPAIR/CASCADE; dài hạn dùng REPLAN.

Thêm giờ tự động theo định mức từng ca, không cần đặt trước/sau ca. Nhiệm vụ ngoài ca chỉ nhập người/ngày/nội dung/tổng phút; người xác nhận chịu trách nhiệm tính hợp lệ, không trùng. Chỉ nhiệm vụ xác nhận mới tính, đếm một lần theo ID; sửa nhiệm vụ thu hồi xác nhận cho tới khi xác nhận lại. Lịch/snapshot cũ giữ nguyên, lần tối ưu sau chụp số liệu mới.
