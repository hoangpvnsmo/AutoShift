# Vận hành lịch V0 / V1 / V2

Ngày nâng cấp: 01/12/2026. Branch: `feature/business-v0-v1-v2`.

## Luồng sử dụng

1. Trong **Kế hoạch năm**, tạo 12 tháng từ tháng nguồn; khai báo giả định, nhân sự, ngày lễ và nhu cầu. Chạy ANNUAL rồi kiểm tra và xác nhận cả kế hoạch. Đây là V0; REPAIR không sửa V0.
2. Chọn tháng trên đầu trang **Lịch trực**, xem V0 hoặc V1 DRAFT. Bấm ô nhân sự/ngày để mở khai báo CT, DT, BKD, OFF; nhân sự và ngày được điền sẵn. Nếu ô đã có yêu cầu, biểu mẫu hiển thị yêu cầu cũ và thông báo thay thế có lưu lịch sử. Chọn trạng thái **Đã duyệt, chờ áp dụng** rồi lưu để đưa vào REPAIR. Cũng có thể nhập hàng loạt trong **Yêu cầu & nguyện vọng**.
3. Bấm **Lập V1 / REPAIR** trong khu lịch nghiệp vụ. Chọn các yêu cầu bắt buộc, ngân sách và thời điểm khóa ca đã bắt đầu. Chế độ này mặc định sửa riêng tháng, lấy V1 DRAFT hiện có hoặc V0 làm nền. Chạy lại nhiều lần vẫn là V1; các lần giải được lưu thành revisions kỹ thuật bên trong.
4. Chọn **V1**, xem 9 hàng kiểm tra dưới lịch: số người, ĐĐPT, gối ca của ba ca. Bấm vào ô kiểm tra để xem yêu cầu/thực tế và người liên quan. Mở chi tiết Validator để xem lỗi nghỉ, chuỗi ca, quyền ca, đăng ký cố định. Lỗi cứng hoặc hard rule chưa kiểm tra đủ sẽ chặn phê duyệt.
5. **Công bố tham khảo và chốt chính thức là hai thao tác riêng.** Ví dụ ngày 20, bấm **Công bố dự kiến** để anh em tham khảo. V1 vẫn đang lập; chưa khóa và chưa tạo V2. Đến ngày 29, có yêu cầu mới thì tiếp tục REPAIR trên V1 gần nhất, sau đó **Công bố lại dự kiến** nếu cần. Cuối cùng bấm **Chốt V1**, ghi người phê duyệt, rồi **Chốt V1 và tạo V2**. Chỉ lúc này V1 mới khóa và V2 mới được sao chép một lần. Chốt lặp lại không sao chép đè V2. Ngày 20/29 chỉ là ví dụ vận hành, không phải ngày cứng trong chương trình.
6. Chọn **V2**, bấm trực tiếp ô muốn đổi, chọn ca 1/2/3 hoặc OFF. Sửa các ô của cả người đổi và người nhận; đổi khác ngày thì sửa đủ các ô liên quan ở cả hai ngày. Ô đã sửa được đánh dấu, bảng hiển thị ngay phân công dự kiến. Không cần bật chế độ đổi ca, nhập lý do hoặc nhập tên người thực hiện.
7. Hệ thống **tự kiểm tra** sau mỗi lần sửa. Trong lúc mới sửa một phần, có thể báo thiếu/thừa người; tiếp tục sửa đủ các ô còn lại. Nút **Lưu thay đổi** chỉ bật khi cả phương án hợp lệ: đủ định biên (hiện tại 3 người/ca), đủ phụ trách, gối ca, quyền ca, giới hạn chuỗi trực (hiện tại 5), ca đêm, nghỉ giữa ca và các hard rules còn bật. Bấm lưu một lần để cập nhật toàn bộ ô trong một transaction; backend kiểm tra lại trước khi ghi. **Hủy thay đổi** bỏ phần đang sửa trên giao diện. Không tự lưu các bước trung gian làm thiếu người; tải lại sau khi lưu vẫn giữ kết quả.
8. Trong **Lịch sử đổi ca**, có thể hoàn tác nếu các ô chưa bị thay đổi tiếp và phương án đảo vẫn qua Validator. Đây là một giao dịch mới có nhật ký, không xóa giao dịch cũ. Khi chưa lưu phần đang sửa, nút hoàn tác lịch sử bị khóa để không trộn hai giao dịch.
9. Bấm **Thống kê năm** để mở cửa sổ riêng, xem từng chỉ tiêu: V0 cả năm, V1 đã duyệt, V0 chưa duyệt, dự báo, chênh lệch trong nhóm tương đương và min/max/trung bình. V2 chỉ có thống kê vận hành ở bảng tháng. Trên bảng tháng, bật **Thống kê chi tiết** để hiện các cột công và số ca bổ sung; mặc định giữ bốn cột Công/Ca 1/Ca 2/Ca 3 cho gọn.

Khi xem V1, chọn **V1 đang lập** hoặc **V1 đã công bố dự kiến**. Bản tham khảo đã công bố được giữ nguyên trong khi người quản lý sửa bản đang lập. Sau khi REPAIR, chương trình báo có cập nhật chưa công bố lại. **Lịch sử công bố dự kiến** lưu các lần công bố và cho tải Excel của từng bản. Công bố dự kiến không được tính là V1 đã chốt trong sổ công bằng năm. Phần **Solver / revisions** được thu gọn để truy xuất công cụ cũ và so sánh; các nút công bố/xác nhận kỹ thuật cũ đã được bỏ khỏi bảng này để tránh nhầm với chốt V1.

## Hai nguồn lịch sử

### Nếu chốt nhầm V1

Dùng lại nút **Lập V1 / REPAIR**, không có nút chính mới. Khi tháng đã chốt, hệ thống hiển thị người/thời gian chốt và số ô V2 đang khác V1 để xác nhận. Bấm **Hủy** không sửa dữ liệu. Bấm **Mở V1 và REPAIR** tạo bản nháp từ **V1 chốt gần nhất**, giữ nguyên V0 và mọi bản lịch cũ, rồi mở hộp REPAIR với revision mới nhất.

Trong lúc lập lại, V2 tạm ngưng đổi ca. Bản sao ban đầu cần được REPAIR theo đầu vào hiện tại trước khi công bố/chốt. **Chốt lại thay toàn bộ V2 bằng V1 mới, không giữ các đổi ca V2 cũ.** Việc thay lịch và ghi nhận chốt diễn ra trong cùng transaction. Chốt lặp lại sau đó vẫn idempotent, không xóa những đổi ca phát sinh sau lần chốt mới.

**Lịch sử mở lại V1** cho tải V1 cũ và xem dữ liệu V2 đã lưu trước khi mở lại. Nhật ký đổi ca cũ vẫn còn, được đánh dấu thuộc V2 cũ và không cho hoàn tác trên V2 mới. Revision vận hành tăng liên tục qua các lần mở/chốt lại; xác nhận từ cửa sổ cũ bị từ chối nếu V1/V2 hoặc đầu vào đã thay đổi. Quy tắc khóa ô, ca đã bắt đầu và kiểm tra biên tháng vẫn được giữ. Cơ sở dữ liệu thật không tự mở lại chỉ vì nâng cấp phần mềm.

| Mục đích | Nguồn | Khi thiếu |
|---|---|---|
| Công bằng các tháng trước | V1 được phê duyệt rõ ràng | Cảnh báo tháng thiếu; không đoán V0 hoặc V1 DRAFT là lịch chính thức |
| Dự báo tháng chưa duyệt | V0 kế hoạch | Báo thiếu tháng trong dashboard |
| Hard rules tháng kế | Đuôi V2; fallback V1 đã duyệt; kế hoạch khi đang ANNUAL | Validator báo thiếu lịch sử, không suy diễn OFF |
| Bối cảnh E05 | Có thể cần 6 ngày theo engine | Ngày ngoài đuôi hard-rule lấy V1 thay vì lấy đổi ca V2 |

`hard_history_days()` tập trung cách tính độ dài từ giới hạn chuỗi và thời gian chuyển ca; hiện tại là 5. Tháng 12 sang tháng 1 được xác định bằng ngày, không chỉ bằng số tháng. Các phép đếm số ca, công, ngày lễ, cuối tuần trong dashboard lấy từ đúng nguồn phiên bản; cuối tuần nghỉ trọn xét giờ ca và dữ liệu tháng bên cạnh, có chỉ tiêu `full_weekends_pending` khi chưa đủ dữ liệu. Dự báo cuối tuần được tính lại trên chuỗi dự báo, không cộng nhầm hai nửa tuần chưa đủ dữ liệu.

## Chiến lược tối ưu

Giữ nguyên CP-SAT, thứ tự Stage3 và E01–E06, REPAIR R1–R8, cơ chế thêm tối đa hai ô khi cân bằng Repair, ngân sách 65/35 và các điều kiện bảo vệ tài nguyên/nghỉ ngắn. Không đổi hard rules. ANNUAL tiếp tục cuốn chiếu và cải thiện toàn năm bằng Year Balance trong ngân sách.

Context cân bằng Repair chuyển sang **V1 các tháng trước đã duyệt + V0 phần còn lại + biến tháng đang giải**. Các đổi ca V2 không đưa vào sổ công bằng. Cân bằng vẫn là mục tiêu mềm, không cam kết mọi người bằng nhau tuyệt đối. ADMIN và SHIFT không bị gộp thành một nhóm so sánh; dashboard còn tách quyền ca và mục tiêu công năm. Các mục tiêu phân bố loại ca, lễ, nghỉ và luân phiên hiện có vẫn được giữ nguyên; bản nâng cấp này không thêm trọng số ưu tiên mới.

Với tháng dữ liệu cũ đã có lịch đang áp dụng khác V0 nhưng chưa được phân loại thành V1, REPAIR dùng **lịch đang áp dụng làm tham chiếu**, giữ nguyên V0 để đối chiếu. Đây không phải tự phê duyệt lịch cũ thành V1. Không được dùng V0 cũ để đổi ngược các ca/ngày đã bắt đầu. Nếu chủ động chọn một bản tham chiếu cũ xung đột phần đã bắt đầu của lịch đang áp dụng, API sẽ từ chối trước khi chạy. Yêu cầu bắt buộc mâu thuẫn với ô khóa, ca đã bắt đầu hoặc ngoài phạm vi sửa được báo rõ tên người, ngày và mã trước/sau, thay vì chỉ hiện `R1 INFEASIBLE`.

Khi đổi ca, Validator kiểm tra toàn tháng theo snapshot chính sách của V1, các đăng ký cố định đang có, khóa ô và ca đã bắt đầu. Nếu có tháng sau đã phê duyệt/công bố, kiểm tra thêm toàn tháng sau với đuôi tháng vừa sửa. Gây lỗi biên sẽ bị từ chối; không tự sửa V1 tháng sau. Tháng sau chưa duyệt được đánh dấu cần kiểm tra lại biên. Phê duyệt luôn kiểm tra lại theo V2 tháng trước mới nhất.

## Schema và transaction

```mermaid
erDiagram
  planning_months ||--o| business_schedules : lifecycle
  business_schedules }o--o| schedule_versions : V0_reference
  business_schedules }o--o| schedule_versions : V1_reference
  schedule_versions }o--|| input_snapshots : frozen_policy
  schedule_versions ||--o{ schedule_assignments : immutable_cells
  business_schedules ||--o{ operational_assignments : V2_cells
  business_schedules ||--o{ swap_logs : atomic_changes
```

- `business_schedules.month_id` là khóa chính: duy nhất một vòng đời nghiệp vụ hiện hành/tháng. V0/V1 trỏ vào các bản kỹ thuật bất biến; phê duyệt có thời điểm/người duyệt. Revision vận hành độc lập với revision đầu vào.
- `operational_assignments`: khóa `(month_id, employee_id, day)`, sao chép khi phê duyệt, cập nhật đúng các ô đổi; chỉ thay toàn bộ khi chốt lại sau quy trình mở V1 đã xác nhận. Engine hiện tại hỗ trợ một mã/người/ngày; mô hình này giữ đúng giới hạn đó.
- `swap_logs`: chỉ lưu change set, actor, nhân sự đồng thuận, lý do, revision trước/sau; có trigger chống sửa/xóa nhật ký. Không sao chép cả tháng sau mỗi lần đổi.
- SQLite writer lock và kiểm tra revision workspace + V2 ngăn ghi đè đồng thời. Lịch và audit commit cùng nhau. Bất kỳ lỗi nào đều rollback.
- Các bảng `schedule_versions`, `input_snapshots`, cấu hình snapshot và phân công kỹ thuật cũ giữ nguyên. Trigger chỉ cho bỏ trạng thái chốt khi đã ghi `v1_reopens` khớp V1, thông tin phê duyệt, revision V2 cũ và bản nháp mới. Bản ghi này lưu toàn bộ V2 cũ và không cho sửa/xóa dữ liệu lịch sử; chỉ cho bổ sung thông tin chốt lại một lần. Mỗi tháng chỉ có tối đa một lần mở lại chưa hoàn tất.

## API chính

| Method | Endpoint | Ý nghĩa |
|---|---|---|
| GET | `/api/business/months/{id}?kind=V0\|V1\|V2` | Lịch, trạng thái, metrics, 9 hàng check, lỗi Validator |
| POST | `/api/business/months/{id}/draft` | Chọn một bản DRAFT hợp lệ làm V1 |
| POST | `/api/business/months/{id}/approve` | Khóa V1 và tạo V2 nguyên tử, idempotent |
| POST | `/api/business/months/{id}/publish-preliminary` | Công bố V1 tham khảo, vẫn cho phép REPAIR; không tạo V2 |
| GET | `/api/business/months/{id}/reopen-preview` | Thông tin V1 đã chốt và số ô V2 khác V1, chưa sửa lịch |
| POST | `/api/business/months/{id}/reopen` | Xác nhận `{revision, expected_v1_id, operational_revision}`, lưu V2 cũ, tạo V1 nháp |
| GET | `/api/business/months/{id}/recovery/{recovery_id}` | Tra cứu V2 và thông tin phê duyệt đã lưu trước lần mở lại |
| POST | `/api/business/months/{id}/swap-preview` | Kiểm tra change set, không ghi lịch |
| POST | `/api/business/months/{id}/swap` | Validate lại, ghi lịch và nhật ký nguyên tử |
| GET | `/api/business/months/{id}/swaps` | Lịch sử đổi ca |
| GET | `/api/business/months/{id}/export?kind=V2` | Xuất đúng lịch đang xem |
| GET | `/api/business/years/{year}` | Sổ công bằng V1 và dự báo V0, không V2 |

Ví dụ body đổi ca:

```json
{"revision":12,"operational_revision":3,"direct_edit":true,"edits":[{"employee_id":7,"day":"2028-01-15","code":"2"},{"employee_id":10,"day":"2028-01-15","code":"1"}]}
```

Phê duyệt nhận `{revision, actor}`. Đổi trực tiếp dùng `direct_edit: true`, không bắt buộc lý do hoặc danh tính/đồng thuận nhập tay. Nhật ký ghi rõ nguồn **Nội bộ (chưa xác thực)** và không tự gán rằng các bên đã xác nhận đồng thuận. API kiểu cũ (`direct_edit: false`) vẫn kiểm tra danh sách đồng thuận như trước. Hệ thống chưa có xác thực hoặc phân quyền admin/approver/employee/viewer cho nhiều người dùng.

Công bố dự kiến nhận `{revision}` và chỉ tạo bản ghi `v1_publications` tham chiếu bản nháp bất biến. Không tăng revision đầu vào chỉ vì công bố metadata, vì thao tác đó không thay đổi yêu cầu hoặc phân công. Truy vấn `?kind=V1&published=true` và xuất Excel với cùng tham số lấy đúng bản đã công bố. Migration `0004` bổ sung bảng công bố; migration `0005` bổ sung lịch sử mở lại V1, giữ nguyên toàn bộ dữ liệu cũ. Mở lại là thao tác xác nhận riêng qua nút REPAIR; chỉ chốt lại mới thay V2.

## Migration và Windows / VS Code

Mở đúng thư mục dự án bằng VS Code, chọn interpreter `.venv\Scripts\python.exe`. Với CSDL có sẵn, dừng app khi không có Solver đang chạy, sao lưu online SQLite có cả WAL, rồi chạy migration:

```powershell
.\.venv\Scripts\python.exe -m autoshift5 backup artifacts\backups\before_business_upgrade.db
.\.venv\Scripts\python.exe -m autoshift5 init
.\start_autoshift.ps1 -NoImport
```

Nếu PowerShell đang chặn chạy script, dùng `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start_autoshift.ps1 -NoImport`; tham số này chỉ áp dụng cho tiến trình khởi chạy đó. Có thể thực hiện trọn bước sao lưu, migration và đối chiếu dữ liệu bằng `.\.venv\Scripts\python.exe -m scripts.upgrade_business` khi không có Solver đang chạy.

Mỗi bản backup phải có tên mới. Migration `0002` thêm ba bảng và ánh xạ `baseline_version_id` sang V0. **Không ánh xạ PLANNED/PUBLISHED/ACTUAL cũ thành V1 APPROVED nếu thiếu chứng cứ lãnh đạo duyệt**. Các tháng cũ vẫn xem được qua lịch sử kỹ thuật; cần lập V1 và phê duyệt rõ ràng để đi vào quy trình mới. Clear năm giữ bản kỹ thuật cũ và audit tham chiếu nghiệp vụ; không Clear tháng có V1 đã duyệt.

Rollback: dừng app, khôi phục **bản sao đã kiểm tra** vào một đường dẫn CSDL khác rồi chạy source của commit trước; không chạy downgrade xóa lịch sử. Giữ backup và database hiện tại để đối chiếu.

## Kiểm chứng và giới hạn

### Tạm tắt kiểm tra giờ CT/ĐT/hành chính

Theo yêu cầu quản lý, có thể tạm dừng riêng `B_WORK_TIME` bằng cấu hình `validate_nonshift_work_time: false`. Validator ghi **NOT_APPLICABLE / TẠM TẮT**, không báo giả là đã kiểm tra đạt. B02/B04 và các hard rules ca trực khác vẫn hoạt động. Snapshot V0/V1 cũ giữ nguyên; bản V1 nháp được tạo revision kỹ thuật mới với cùng phân công để kiểm tra lại theo chính sách mới, không chạy Solver và không tự phê duyệt.

```powershell
.\.venv\Scripts\python.exe -m autoshift5.validation_policy --work-time off
# Bật lại khi đã thống nhất giờ làm và ngưỡng nghỉ:
.\.venv\Scripts\python.exe -m autoshift5.validation_policy --work-time on
```

Mặc định áp dụng các tháng trong workspace; thêm `--month-id <id>` để giới hạn tháng. Công cụ sao lưu CSDL trước khi đổi, lưu audit và không chạy khi có Solver hoạt động. Nếu phân công nháp không còn đáp ứng các yêu cầu hiện tại, cần REPAIR lại; việc tắt rule không bỏ qua các lỗi khác. Bật lại sẽ kiểm tra nghiêm ngặt các đầu vào/bản nháp mới; lịch đã phê duyệt tiếp tục sử dụng snapshot chính sách của chính lịch đó.

Kết quả audit/benchmark: [BUSINESS_UPGRADE_REPORT.md](BUSINESS_UPGRADE_REPORT.md). Các script tái hiện nằm trong `scripts/benchmark_business.py` và `scripts/e2e_business.cjs`; unit/integration test trong `tests/test_business_lifecycle.py` và component tests.

Triển khai này phục vụ desktop localhost. Chưa có đăng nhập, token/session và phân quyền nhiều người dùng. Chưa hỗ trợ người dùng tự đổi xuyên hai tháng trong một giao dịch web; thay đổi gây lỗi tháng sau đã công bố bị chặn. Cần dùng luồng quản trị phối hợp thay vì tự động sửa V1 đã khóa. Các lịch cũ thiếu chứng cứ phê duyệt phải được rà soát, không tự đánh dấu đã duyệt. Thời gian CT/DT/T chưa khai báo đủ trong policy vẫn có thể làm Validator trả INCOMPLETE và chặn phê duyệt.
