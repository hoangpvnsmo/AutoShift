# Quy tắc và hàm mục tiêu

## Hard rules và cấu hình

Mã rule lấy từ `validator/catalog.py`; Solver dựng ràng buộc trong `core/constraints`, Validator kiểm tra mã trực tiếp trong `validator`. Giá trị giới hạn lấy từ RuleProfile/snapshot, không hardcode số nhân sự, tháng hoặc năm trong thuật toán.

- Một người/ngày có đúng một mã; ca trực là 1/2/3. Định biên là số chính xác theo ngày/ca, không tự tăng theo `preferred`.
- ĐĐPT nằm trong tổng người của ca, phải có quyền phụ trách hiệu lực và thuộc SHIFT.
- Quyền ca và nhóm dùng `employee_on(data, employee, day)`. Quyền quan hệ theo ngày được tổng hợp, sau đó áp `staff_changes` theo ưu tiên đã có. ADMIN hỗ trợ còn phải qua quyền cá nhân và chính sách ADMIN chung.
- Chuỗi trực/đêm, chuyển ca, nghỉ tối thiểu và nối tiếp đều xét biên. Không suy diễn lịch sử thiếu thành OFF.
- Công cơ bản: ca 1/2/3, CT, DT, T = 1; OFF, BKD = 0. SHIFT không tự sinh T; ADMIN sinh T ngày làm việc khi không đi ca/không có yêu cầu khác.
- Thiếu công chuẩn chỉ báo cáo. Công vượt là mục tiêu hạn chế, không tự làm bài toán vô nghiệm.
- B_WORK_TIME là phần kiểm tra giờ CT/DT/T/BKD. Khi công tắc hiện hành tắt, ghi rõ OFF; khi bật mà thiếu giờ thì NOT_CHECKED, không được tự coi là đã kiểm tra đủ. Các rule nghỉ giữa ca trực vẫn còn hiệu lực.

Mặc định quyền hỗ trợ ADMIN chưa khai báo là true để giữ hành vi cũ, không thay đổi quyền ca. Ngoại lệ ưu tiên trong khoảng ngày đóng; chồng lấn mâu thuẫn bị chặn cả ở nghiệp vụ và CSDL. ADMIN không có quyền hỗ trợ không được đi ca nào. Người được phép không bắt buộc đi ca; mục tiêu hạn chế ADMIN vẫn đứng trước các mục tiêu cân bằng.

Phần danh mục đầy đủ ở cuối tài liệu liệt kê criterion, nguồn thực thi và test. Những mục `CFG_*`/`REPAIR` trong catalog gốc mô tả công tắc engine cũ; không có nghĩa chế độ REPAIR web chưa được triển khai.

## Tối ưu tháng FRESH/RESUME

Vector được so từ trái sang phải. Mục tiêu sau chỉ cải thiện khi giữ kết quả các tầng trước; không đổi thành tổng trọng số tùy ý.

| Thứ tự | Nội dung |
|---|---|
| Stage 3 | Vượt công SHIFT → số ca ADMIN → chênh max-min công SHIFT → tổng lệch công SHIFT → lệch số ca ADMIN trong tháng |
| E01 | Max và tổng chênh các loại ca được phép của mỗi người |
| E02 | Max và tổng chênh ca đêm trong nhóm cùng quyền/công chuẩn |
| E03a | Cân bằng trực lễ |
| E03b | Cân bằng trực T7/CN không trùng lễ |
| E04a | Tổng OFF lẻ → người có nhiều OFF lẻ nhất → phần OFF dư sau 3 ngày |
| E04b | Người chưa có cuối tuần trọn → số cuối tuần không trọn → chênh nghỉ trọn → chênh cụm nghỉ |
| E05 | Nghỉ ngắn → dư chuỗi cùng loại >2 → dư cùng loại >3 trong cửa sổ 7 ngày → bất lợi lớn nhất/người |
| E06 | Tổng trọng số nguyện vọng không đáp ứng |

Stage 3 dùng trọng số tính từ cận trên để biểu diễn thứ tự tuyệt đối trong tầng; các tầng kế tiếp giải/khóa theo registry. Không thay cách này trong refactor. Cờ mềm chỉ bật/tắt tầng được hỗ trợ. `preferred` và các công tắc ADMIN cũ chưa điều khiển độc lập một tầng riêng; không tự thêm nghiệp vụ cho chúng.

RESUME dùng checkpoint sau khi kiểm tra fingerprint, lịch và điểm tính lại, chỉ kế thừa prefix có bằng chứng. FRESH giải mới; checkpoint hợp lệ tốt hơn không bị ghi đè bởi nghiệm kém hơn. LNS/ALNS chọn vùng sửa và điều chỉnh quota trong ngân sách; vô nghiệm ở một vùng không chứng minh vô nghiệm toàn cục.

## REPAIR: ổn định trước, cân bằng có giới hạn

Đặt `z(i,d)=1` khi mã mới khác baseline. Lịch tham chiếu phải đủ cells và đúng roster; chỉ thêm slot OFF cho nhân sự mới có khai báo/ngày hiệu lực rõ ràng. Ô khóa, ngoài phạm vi, ca đã bắt đầu là ràng buộc cứng.

| Tầng | Đại lượng giảm |
|---|---|
| R1 | `sum z(i,d)`: tổng ô đổi |
| R2 | Số người khác bị ảnh hưởng, loại nhân sự trực tiếp có yêu cầu |
| R3 | Tổng ô đổi có trọng số thời điểm; tháng/ngày gần và lịch đã công bố có chi phí lớn hơn |
| R4 | Phần tăng công vượt, rồi phần tăng ADMIN so baseline |
| R5 | Nghỉ ngắn mới xuất hiện |
| R6 | Tổng trị tuyệt đối thay đổi công của từng người |
| R7 | Số ô khác nền năm khi có V0 |
| R8 | Các tầng chất lượng tháng đang bật |

Số ngày tìm kiếm mở theo bán kính 0, 1, 3, 7 rồi toàn phạm vi khi cần. FAST có thể dừng sớm; OPTIMAL tiếp tục mở rộng. Chỉ công bố “R1 nhỏ nhất toàn phạm vi” khi có certificate phù hợp hoặc R1 bằng 0. CASCADE tính cả gói, ưu tiên thêm số tháng bị đổi sau tổng ô; FRESH liên kết không tính phần tháng gốc được xếp lại vào quota ổn định của các tháng sau.

Khi bật **Cân bằng ca khi Repair**, trước hết có nghiệm REPAIR gốc hợp lệ. Bước cân được mở tối đa số ô bổ sung cho phép (hiện giới hạn 0–2), vẫn chịu `max_changes` tổng. Không được tăng phần tăng nguồn lực hoặc nghỉ ngắn so nghiệm gốc. Trong quota này mới ưu tiên ledger công quy đổi khi bật, tổng ca năm, tổng ca tháng và ca đêm. Vì vậy hệ thống không dùng “ít đổi nhất” để dồn người vốn đã nhiều ca khi có phương án cân bằng trong quota đã thống nhất. Không tự nới quota để làm đẹp báo cáo.

## Cân bằng năm theo mức tham gia

Với người `i`, mỗi chỉ tiêu có trọng số phơi nhiễm `w_i` từ ngày được tham gia SHIFT, quyền ca, ngày khả dụng và tỷ lệ công chuẩn. Ví dụ tổng ca loại trừ ngày có yêu cầu OFF/CT/DT/BKD; ca đêm còn cần quyền ca 1. Người vào/ra giữa năm không bị so bằng số ca thô với người trực cả năm.

Đặt `x_i` là số lượt/công của người, `W=sum w_i`, `X=sum x_i`:

```text
Mục tiêu cá nhân = X * w_i / W
Độ lệch nguyên = abs(W * x_i - w_i * X)
Tối ưu độ lệch lớn nhất, rồi tổng độ lệch
```

Tính bằng số nguyên/Fraction và chuẩn hóa GCD; không dựa vào sai số float. Mục tiêu hiển thị có cận dưới/trên khi không chia hết. Bình đẳng là mục tiêu mềm sau hard rules và nguồn lực, không phải bảo đảm mọi người bằng tuyệt đối.

YEAR BALANCE: công vượt cơ bản → ADMIN → công quy đổi nếu bật → tổng ca năm → ca cuối tuần năm → nâng mức nghỉ trọn thấp nhất và giảm chênh nghỉ → tăng tổng nghỉ trọn → chênh công tháng → số ô đổi. Cuối tuần năm gồm cả ngày lễ rơi vào T7/CN; khác E03b tháng vốn tách ngày lễ. Dùng ExchangeSearch và CP windows hiện có; không bỏ tầng hoặc đổi thứ tự.

Khoản công chuẩn/công vượt tháng và spread Stage 3 vẫn theo định danh nhóm tháng hiện hành. Chưa có quy định chia quota tháng riêng khi chuyển nhóm giữa tháng, nên refactor không tự chia lại. Các bộ đếm nghĩa vụ/ca SHIFT và ADMIN, trọng số tham gia, quyền ngày đã được thống nhất theo ngày hiệu lực; báo cáo nhóm so sánh cũng phân biệt thời gian tham gia khác nhau.

## Công quy đổi

```text
Công cơ bản = sum credit(code)
Phút tự động = sum định mức thêm giờ của từng ca
Công thêm giờ = (phút tự động + phút nhiệm vụ đã xác nhận) / phút_mỗi_công
Công quy đổi = công cơ bản + công thêm giờ
```

Mặc định: 480 phút/công, ca 1 thêm 45 phút, ca 2/3 thêm 30 phút; chỉ có hiệu lực khi bật policy. Phút tự động là định mức, không yêu cầu khoảng giờ trước/sau ca. Nhiệm vụ ngoài ca chỉ nhập tổng thời lượng; người xác nhận chịu trách nhiệm không tính trùng. Một ID nhiệm vụ xác nhận chỉ đếm một lần dù xuất hiện trong nhiều snapshot tháng.

Tổng công năm dùng V1 đã chốt + V0 hiện hành cho phần còn lại. Nhiệm vụ xác nhận cập nhật nghĩa vụ cho lần tối ưu kế tiếp; V2 không thay mục tiêu năm. Phân bổ nghĩa vụ trực còn lại khấu trừ công ngoài ca/CT/DT theo trọng số hiện có, không thay định biên hoặc công chuẩn. `core/data/overtime.py` là định nghĩa tính phút dùng chung; snapshot giữ policy và nhiệm vụ tại lúc chạy.

## REPLAN

Thứ tự: hard rules → công vượt theo chuẩn tháng → ADMIN → công quy đổi năm nếu bật → tổng ca/công năm theo mức tham gia → tổng công và tổng ca từng tháng → từng loại ca, cuối tuần/lễ năm → E01–E06 đang bật → ô đổi → người khác ảnh hưởng → giữ tháng gần. Phần quá khứ/V1 đã chốt là ledger cố định; V2 chỉ làm biên/prefix vật lý. Giảm số ô là sau cân bằng để không dồn tải vào vài người.

Công vượt của một người/tháng là `max(0, công cơ bản tháng − công chuẩn cá nhân tháng)`. Công chuẩn giữ cách tính hiện tại (ngày làm việc sau khi trừ cuối tuần, ngày lễ và cấu hình cá nhân); V0 chỉ là lịch tham chiếu để tính số ô đổi. Công quy đổi thêm giờ không thay công cơ bản trong phép tính công vượt.

Cân tháng so sánh những người SHIFT có cùng nhóm quyền ca, theo ngày tham gia và tỷ lệ công chuẩn. OFF/BKD giảm khả năng nhận công; CT/ĐT vẫn có công nhưng giảm khả năng nhận ca trực. Mỗi chỉ tiêu ưu tiên giảm lệch lớn nhất rồi tổng lệch so với phần phân bổ theo trọng số; lệch tháng tính theo phần trăm một công/ca để các tháng có thang đo chung. Không bắt các tháng có biến động hoặc đăng ký khác nhau phải có số ca bằng hệt nhau.

REPLAN dùng mô hình hard rules liên kết của CASCADE: thử giữ ca SHIFT cũ để tìm nghiệm gần V0 và không tăng nguồn lực; nếu không được thì mở phạm vi, cho phép ADMIN hợp lệ khi cần. Bước chuyển/đổi ca của YEAR BALANCE cân nhanh bằng bộ đếm cập nhật, sau đó CP-SAT cải thiện các cửa sổ tháng có biên cố định. Cân năm/tháng chạy trước chất lượng chi tiết; các cận đã đạt luôn được bảo vệ. Không gọi FRESH, không tạo lõi Solver hoặc bảng dữ liệu mới. Khi hết thời gian/UNKNOWN, giữ nghiệm hợp lệ và ghi rõ tầng chưa chứng minh tối ưu; không coi đó là chứng nhận tối ưu toàn năm.

Thay đổi bắt buộc do rút quyền/rút người và thay đổi bổ sung được gắn nhãn riêng khi review. Lý do, ngày hiệu lực, snapshot/run nguồn và đầy đủ tham chiếu lịch năm được lưu khi xác nhận. Chạy thử/hủy không tạo revision chính thức. `replan_objectives.py` tạo biểu thức và tính lại độc lập; CASCADE vẫn là vòng Solver.

## Giới hạn của bằng chứng

Một nghiệm được lưu phải qua Validator, nhưng FEASIBLE trong thời gian hữu hạn không chứng minh tối ưu toàn cục. Benchmark cố định lịch chứng minh vector/hard rules khớp trên lịch đó; benchmark CP Stage 3 không được diễn giải thành chứng minh tối ưu toàn bộ E01–E06. Test vét cạn nhỏ, test khóa tầng, full workflow và đối chứng nhiều lượt bổ sung các loại bằng chứng khác nhau.

## Danh mục rule từ mã nguồn

<!-- RULE_CATALOG -->

| ID / kind | Criterion | Source | Tests (`tests/`) |
|---|---|---|---|
| INPUT_GRID / HARD | Đúng một mã 1/2/3/OFF/CT/DT/BKD/T cho từng ID và ngày trong tháng; không thiếu, thừa hoặc trùng. | core/reporting/schedule_report.py:collect_report; core/data/data_loader.py:CODES | test_input, test_validator51, test_validator52 |
| INPUT_HISTORY / HARD | Đủ max(giới hạn đêm, giới hạn ngày trực, 1) ngày trước tháng, mọi ID có mã hợp lệ; không mặc định OFF. | core/data/data_loader.py:load_data; core/validation/sequence_checks.py:history_codes | test_input, test_validator51, test_validator52 |
| INPUT_CONFIG / HARD | Kiểm tra ID, quyền ca, ngày lễ, Requests, Preferences, cấu hình nhu cầu, giờ ca, công và ADMIN; không suy diễn cấu hình thiếu. | core/data/data_loader.py:load_data; core/validation/credit_checks.py:request_map; core/validation/admin_checks.py:admin_policy; core/validation/transition_checks.py:transition_config; core/objectives/preference_checks.py:validate_preferences | test_input, test_validator51, test_validator52 |
| A01 / HARD | Kiểm tra đủ ba ca 1/2/3 trên mọi ngày theo lịch tháng. | core/model/model_builder.py:build_model; core/validation/credit_checks.py:check_staffing | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| A02 / HARD | Số người mỗi ca >= staff_per_shift[ca].min. | core/constraints/hard_constraints.py:add_staffing_constraints | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| A03 / HARD | Số phụ trách >= min_leaders_per_shift; phụ trách nằm trong tổng số người. | core/constraints/hard_constraints.py:add_staffing_constraints | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| A04 / HARD | Số người mỗi ca <= staff_per_shift[ca].max. | core/constraints/hard_constraints.py:add_staffing_constraints | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| A05 / HARD | Một ID/ngày chỉ có một trạng thái; tối đa một ca. | core/model/model_builder.py:build_model | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| A06 / HARD | Ca thuộc allowed_shifts của nhân sự. | core/constraints/hard_constraints.py:add_shift_eligibility | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| A07 / HARD | Mỗi ca có đủ min_previous_day_staff người đã trực bất kỳ ca 1/2/3 ngày trước; ngày 1 dùng Previous. | core/constraints/hard_constraints.py:add_previous_day_continuity | test_staffing, test_continuity, test_effective_inputs, test_validator52 |
| B01 / HARD | Không vượt max_consecutive_night_shifts, kể cả nối tháng. | core/constraints/hard_constraints.py:add_consecutive_shift_constraints; core/validation/sequence_checks.py:check_sequences | test_sequences, test_transitions, test_validator53, test_work_time_toggle |
| B02 / HARD | Không có cặp ca liền ngày thuộc forbidden_transitions (bắt buộc có 3->1). | core/validation/transition_checks.py:transition_config; core/validation/transition_checks.py:check_transitions | test_sequences, test_transitions, test_validator53, test_work_time_toggle |
| B03 / HARD | Không vượt max_consecutive_shift_days; chỉ ca 1/2/3 tính vào chuỗi, không tính T/CT/DT/BKD. | core/validation/sequence_checks.py:check_sequences | test_sequences, test_transitions, test_validator53, test_work_time_toggle |
| B04 / HARD | Tính bằng datetime từ shift_hours, kể cả qua OFF và biên tháng; >= min_rest_hours; không thay thế kiểm tra giờ phi ca. | core/validation/transition_checks.py:check_transitions; core/constraints/hard_constraints.py:add_shift_transition_constraints | test_sequences, test_transitions, test_validator53, test_work_time_toggle |
| B05 / HARD | Áp dụng A07, B01/B02/B03/B04 qua Previous; không xét vi phạm chỉ nằm trong quá khứ. | core/validation/sequence_checks.py:history_codes; core/validation/transition_checks.py:check_transitions | test_sequences, test_transitions, test_validator53, test_work_time_toggle |
| B_WORK_TIME / HARD | BKD không làm việc; DT/CT/T có thể nối ca 1 ngày ghi lịch kế tiếp. Giờ thực tế và ngưỡng nghỉ phi ca chỉ kiểm tra khi có chính sách; thiếu dữ liệu thì NOT_CHECKED. | core/validation/transition_checks.py:check_transitions | test_sequences, test_transitions, test_validator53, test_work_time_toggle |
| C_DEMAND / HARD | DEMAND_BASED: số người = nhu cầu ngày/ca, mặc định min nếu không khai báo; không dùng preferred để tăng người. | core/constraints/credit_constraints.py:add_demand_constraints; core/validation/credit_checks.py:demand_requirements | test_credits, test_admin, test_validator52 |
| C_REQUEST_NONSHIFT / HARD | Mã lịch thực tế phải đúng mã đăng ký cứng; không trực ca cùng ngày. Không tự đổi mã phi ca khi kiểm tra lịch Excel. | core/constraints/admin_constraints.py:add_all_request_constraints; core/validation/admin_checks.py:check_admin_credits | test_credits, test_admin, test_validator52 |
| C08 / HARD | Đúng ca đã đăng ký trong Requests. | core/constraints/admin_constraints.py:add_all_request_constraints; core/validation/admin_checks.py:check_admin_credits | test_credits, test_admin, test_validator52 |
| C_CODES / HARD | SHIFT không có T; CT/DT/BKD chỉ theo Requests; OFF mặc định nếu SHIFT không trực và không có yêu cầu. ADMIN theo D_T. | core/validation/admin_checks.py:check_admin_credits | test_credits, test_admin, test_validator52 |
| C_CREDIT / HARD | Ca 1/2/3, CT, DT, T = 1; OFF/BKD = 0; công tính từ mã thực tế. | core/validation/credit_checks.py:check_work_credit; core/validation/admin_checks.py:AdminCreditRow | test_credits, test_admin, test_validator52 |
| C_TARGET / INFO | Công chuẩn = ngày thường không lễ hoặc target_credit cá nhân; thiếu công chỉ thống kê, vượt công cảnh báo cần xem xét, không tự coi vô nghiệm. | core/data/calendar_utils.py:standard_credit; core/validation/credit_checks.py:target_credit; core/reporting/schedule_report.py:print_report | test_credits, test_admin, test_validator52 |
| D_ALLOWED / HARD | enabled; ca 2/3 thuộc cả hai quyền; không phụ trách, không trực T7/CN; ngày lễ trong tuần chỉ khi allow_holiday. | core/validation/admin_checks.py:admin_allowed; core/data/data_loader.py:load_data; core/constraints/admin_constraints.py:add_admin_constraints | test_admin, test_admin_support, test_direct_swap |
| D06 / HARD | Tổng số ca kể cả cố định <= max_shifts_per_person nếu không null. | core/constraints/admin_constraints.py:add_admin_constraints; core/validation/admin_checks.py:check_admin_credits | test_admin, test_admin_support, test_direct_swap |
| D_T / HARD | ADMIN không trực/không có Requests: T ngày thường không lễ, OFF ngày nghỉ/lễ; ca thay T; Requests phi ca được giữ nguyên. | core/constraints/admin_constraints.py:add_workforce_objective; core/validation/admin_checks.py:check_admin_credits | test_admin, test_admin_support, test_direct_swap |
| STAGE3 / OBJECTIVE | Lex: tổng vượt SHIFT, tổng ca ADMIN, gap công SHIFT, tổng \|n*công - tổng công\| SHIFT, tổng \|a*ca hỗ trợ - tổng hỗ trợ\| ADMIN. | core/constraints/admin_constraints.py:add_workforce_objective; core/objectives/quality_checks.py:workforce_score | test_credits, test_admin, test_engine |
| E01 / OBJECTIVE | SHIFT: max và tổng gap giữa các loại ca được phép của từng người. | core/objectives/quality_checks.py:shift_balance_score | test_quality |
| E02 / OBJECTIVE | SHIFT có quyền ca 1; nhóm cùng quyền ca và công chuẩn; max và tổng gap ca đêm. | core/objectives/night_checks.py:night_score | test_night_balance |
| E03a / OBJECTIVE | SHIFT: gap và tổng lệch nguyên số lượt trực ngày lễ theo nhãn ngày. | core/objectives/day_balance_v2.py:day_score_v2 | test_day_balance_v2 |
| E03b / OBJECTIVE | SHIFT: gap và tổng lệch nguyên số lượt trực T7/CN không trùng lễ. | core/objectives/day_balance_v2.py:day_score_v2; core/objectives/day_balance_checks.py:day_sets | test_day_balance_v2 |
| E04a / OBJECTIVE | SHIFT: tổng OFF lẻ, max OFF lẻ/người, số OFF dư sau 3; không coi CT/DT/BKD là OFF; không suy diễn biên chưa biết. | core/objectives/rest_checks.py:rest_scores; core/objectives/rest_checks.py:rest_windows | test_rest_balance |
| E04b / OBJECTIVE | SHIFT: số người chưa có cuối tuần trọn, tổng cặp người/cuối tuần không trọn, gap cuối tuần trọn, gap đợt OFF >=2. Xét giờ ca; kỳ thiếu dữ liệu báo chờ. | core/objectives/rest_checks.py:rest_scores; core/objectives/rest_checks.py:rest_windows | test_rest_balance |
| E05 / OBJECTIVE | SHIFT: nghỉ ngắn, dư chuỗi cùng loại >2, dư cùng loại >3 trong cửa sổ 7 ngày, max bất lợi/người; tổng chuyển chỉ thống kê. | core/objectives/flexible_rotation.py:flexible_score; core/objectives/rotation_checks.py:preferred_rest_minutes | test_rotation, test_flexible49 |
| E06 / OBJECTIVE | Tổng trọng số không đáp ứng; PREFER_OFF chỉ OFF; PREFER_WORK chỉ ca 1/2/3; PREFER_SHIFT/AVOID_SHIFT xét ca chỉ định. | core/objectives/preference_checks.py:preference_score; core/objectives/preference_checks.py:satisfied | test_preferences |
| CFG_PREFERRED / INFO | Có trường preferred nhưng chỉ kiểm tra giới hạn; prefer_staffing chưa điều khiển mục tiêu riêng. | core/constraints/hard_constraints.py:add_staffing_constraints; core/engine/engine_config.py:STAGES | test_credits, test_admin, test_validator52 |
| CFG_ADMIN_FLAGS / INFO | minimize_admin_support và balance_admin_support chưa điều khiển độc lập; Stage 3 luôn có hai mục tiêu ADMIN. | core/constraints/admin_constraints.py:add_workforce_objective; core/engine/engine_config.py:STAGES | test_credits, test_admin, test_validator52 |
| REPAIR / INFO | Công tắc minimize_schedule_changes của pipeline FRESH cũ không phải chế độ REPAIR web. REPAIR web có R1–R8 và CASCADE riêng, được mô tả ở trên. | core/engine/engine_config.py:STAGES | test_v50, test_cascade, test_repair_balance |
