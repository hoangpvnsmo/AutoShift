# Cơ sở dữ liệu

SQLite ở `data/autoshift.db`, bật foreign keys, WAL và transaction tường minh. Hiện có **36 bảng nghiệp vụ** trong ORM và `alembic_version` quản lý schema. Schema `0009` bỏ cột V0 trùng; không xóa lịch, snapshot hoặc revision.

Bản sao vận hành còn có bảng lịch sử `v1_amendments` từ thử nghiệm cũ, không còn bộ ghi/ORM/route hiện hành; lần khảo sát có 0 dòng. Bảng này có id, month_id, base_version_id, draft_version_id, status, mốc/người duyệt gốc, created_at và mốc/người duyệt mới. Giữ nguyên để tránh tự xóa hồ sơ cũ. Vì vậy DB mới có 37 bảng kể cả Alembic, bản sao cũ có 38; không nhầm số bảng vật lý với 36 bảng nghiệp vụ hiện hành.

## Quan hệ chính

```mermaid
erDiagram
 annual_plans ||--o{ planning_months : contains
 annual_plans ||--o{ annual_revisions : revisions
 rule_profiles ||--o{ planning_months : current_rules
 planning_months ||--o{ employee_monthly_settings : roster
 employees ||--o{ employee_monthly_settings : identity
 employees ||--o{ employee_permissions : dated_grants
 employees ||--o| admin_support_defaults : support
 employees ||--o{ admin_support_exceptions : exceptions
 planning_months ||--o{ staffing_demands : demand
 planning_months ||--o{ input_snapshots : captured_inputs
 input_snapshots ||--o{ schedule_versions : solved_from
 schedule_versions ||--o{ schedule_assignments : cells
 planning_months ||--o| business_schedules : lifecycle
 business_schedules ||--o{ operational_assignments : V2
 business_schedules ||--o{ swap_logs : operational_history
 business_schedules ||--o{ v1_publications : provisional
 business_schedules ||--o{ v1_reopens : recovery_archive
 employees ||--o{ overtime_entries : outside_work
 overtime_entries ||--o{ overtime_revisions : entry_history
```

Sơ đồ trên lược các đường phụ để dễ đọc; phần bảng/cột dưới liệt kê FK thật. Các tham chiếu version trong JSON revision năm được kiểm tra ở nghiệp vụ, không phải FK SQL theo từng phần tử JSON.

## Nguồn chính thức, lịch sử và dữ liệu dẫn xuất

| Thông tin | Nguồn hiện hành | Lịch sử / ý nghĩa phần lặp |
|---|---|---|
| V0 | `planning_months.baseline_version_id` | `annual_revisions.versions` là bản đồ đầy đủ của từng revision. `v0_id` API chỉ là thuộc tính đọc dẫn xuất |
| Lịch kỹ thuật đã áp dụng | `planning_months.current_version_id` | Khác V1 nháp; vẫn cần cho vận hành/CLI và CAS con trỏ |
| V1 nháp/chốt | `business_schedules.v1_id`, `approved_at` | `schedule_versions` + cells bất biến và publications/reopens giữ bản đã công bố/chốt trước |
| V2 | `operational_assignments` | `swap_logs` lưu giao dịch, `v1_reopens.operational_snapshot` lưu V2 cũ khi mở lại; lặp có chủ đích vì V2 có thể thay đổi |
| Danh tính nhân sự | `employees` | `employee_monthly_settings` là cấu hình nghiệp vụ từng tháng, không phải cache hồ sơ toàn cục |
| Vai trò/quyền ngày | MonthlySetting + `employee_permissions` + `RuleProfile.staff_changes` theo thứ tự resolver | Snapshot giữ cấu hình đã tổng hợp; `dated_shift_permissions` chỉ là bản chiếu đầu vào, không có bộ ghi cấu hình thứ hai |
| Hỗ trợ ADMIN | `admin_support_defaults`, `admin_support_exceptions` | Chỉ lưu mặc định và ngoại lệ, không nhân bản theo tháng; snapshot chụp quyền tại lần giải |
| Giới hạn/giờ ca/chính sách | RuleProfile hiện hành của tháng | Profile cũ và JSON snapshot được giữ để hậu kiểm |
| Nhu cầu ngày/ca | `staffing_demands` thắng khi có bản ghi | RuleProfile/JSON cung cấp mặc định nhập liệu; loader hợp nhất thành một input CP. Dữ liệu import/năm bình thường tạo đủ các dòng ngày/ca; không sửa đồng thời hai nguồn từ UI |
| Lễ, yêu cầu, nguyện vọng, khóa | Các bảng tương ứng | RequestRevision và snapshot giữ lịch sử; request APPLIED vẫn là yêu cầu cứng cho lần lập sau nếu chưa hủy |
| Mã công/công cơ bản | `core/data/work_codes.py`, bảng `work_codes` đối chiếu FK | JSON trong snapshot giữ cấu hình lúc chạy; giá trị cơ bản đã thống nhất không là tuỳ chọn độc lập của mỗi nơi |
| Thêm giờ | `overtime_policy`, nhiệm vụ `CONFIRMED` | OvertimeRevision và snapshot bảo toàn policy/thời lượng lúc chạy; thống kê năm đếm ID xác nhận một lần |
| Công/thống kê | Tính lại từ nguồn lịch đã chỉ rõ | Không tạo bảng tổng công tháng/năm hoặc cache thống kê cần đồng bộ thủ công |
| Chất lượng/chứng minh | `objective_scores`, `validation_results`, proof của version/run | Là bằng chứng của lần chạy, không phải một bảng tổng công hiện hành khác |
| Ghi đồng thời | `input_state` bản ghi ID 1 | Fingerprint trong snapshot/run kiểm tra hiệu lực theo phạm vi; không thêm nhiều cột revision song song |

`Employee.active_from/active_until` là metadata hồ sơ hiện có; quyền tham gia lập lịch được biểu diễn qua roster tháng và staff_changes. Refactor không tự thêm một hard rule mới từ các trường metadata chưa có quy định áp dụng thống nhất.

## Ranh giới đọc/ghi

- Input hiện tại: các thao tác nhân sự/yêu cầu/cấu hình ghi bảng chính thức trong transaction và bump CAS.
- Snapshot: repository tạo payload/digest/source evidence; không sửa sau khi lưu. Phiên bản xác nhận/cells/score/validation có guard bất biến.
- VersionService lưu một candidate cùng cells/validation/score/change records và draft lifecycle.
- Chốt V1 lưu V2, mốc chốt, con trỏ và audit trong cùng transaction. Swap lưu cells, operational revision và log cùng nhau.
- REPLAN xác nhận lưu version mới, revision năm đầy đủ, input tương lai và chuyển V0 trong cùng transaction. Tháng không đổi tái sử dụng version, không copy cells/snapshot.
- GET không tạo lifecycle hoặc thay revision. Download HTTP có file tạm riêng; exports CLI và backup không bị dọn tự động.

Sửa quyền cả tháng thay phần quyền giao với tháng được chọn và giữ phần trước/sau của các khoảng cũ. Không để quyền từng phần tháng cũ vô tình bật lại ca vừa bị thu hồi. Snapshot/lịch cũ không bị sửa theo input mới.

## Toàn vẹn và migration

FK/unique/check trong schema bảo vệ khóa, mã ca và tham chiếu; trigger bổ sung bất biến, cùng tháng cho các con trỏ/parent/snapshot, và ngoại lệ ADMIN không chồng lấn mâu thuẫn. API vẫn kiểm tra DTO và nghiệp vụ, không dựa riêng vào HTTP 200.

Các nhóm trigger trong `autoshift5/db_guards.py`: bảo vệ overtime/annual revisions; bảo vệ swap/publication/reopen audit; không sửa/xóa assignments/snapshots/profiles/change records; không sửa version đã xác nhận hoặc thêm cells sau xác nhận; chỉ mở V1 đã chốt khi có hồ sơ reopen tương ứng; kiểm tra tham chiếu version/snapshot cùng tháng; chặn ngoại lệ ADMIN chồng lấn mâu thuẫn. Unique index `one_open_v1_recovery` bảo đảm chỉ một lần mở lại chưa kết thúc cho mỗi tháng. Guards được cài theo bảng thực sự tồn tại để vẫn chạy được ở các migration head lịch sử.

Các migration 0001–0008 dùng DDL đóng băng theo schema lịch sử, không import ORM mới rồi giả lập schema cũ. Migration 0009 kiểm tra V0 cũ khớp baseline trước khi bỏ cột và rebuild bảng có FK SQLite. Chỉ connection bảo trì tạm tắt FK trước transaction; kiểm tra lại FK trước commit, app connections luôn bật FK.

`migration_service.upgrade_database` từ chối job đang chạy, tạo online backup, nâng schema, kiểm tra hàng/cột cũ, `integrity_check` và `foreign_key_check`. Chỉ bỏ cột dẫn xuất đã được chứng minh. Nếu V0 không khớp, migration rollback và yêu cầu xử lý trên backup; không đoán nguồn đúng. Downgrade dùng khôi phục backup với source tương ứng, không tự xóa lịch sử.

Các tham chiếu JSON, digest snapshot và độ đầy đủ grid cần kiểm tra bổ sung ngoài FK. Không coi `audit_logs.entity_id` là FK: đây là định danh sự kiện, có thể nhắc đối tượng đã xóa trong thao tác Clear có chủ đích.

## Danh mục schema hiện tại

<!-- SCHEMA_REFERENCE -->

### `admin_support_defaults`

Quyền hỗ trợ mặc định theo người, chỉ lưu khi khai báo.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| employee_id | INTEGER | False | True | employees.id |
| allowed | BOOLEAN | False | False |  |

### `admin_support_exceptions`

Ngoại lệ đóng từ-ngày/đến-ngày; không cho quyền mâu thuẫn chồng lấn.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| employee_id | INTEGER | False | False | employees.id |
| valid_from | DATE | False | False |  |
| valid_until | DATE | False | False |  |
| allowed | BOOLEAN | False | False |  |

Constraints: `UNIQUE(employee_id,valid_from,valid_until)`; `valid_until>=valid_from`.

Indexes: `ix_admin_support_exceptions_employee_id(employee_id)`.

### `annual_plans`

Nhóm tháng theo kế hoạch năm, giả định và trạng thái khóa nền.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| name | VARCHAR(150) | False | False |  |
| year | INTEGER | False | False |  |
| status | VARCHAR(20) | False | False |  ; default=DRAFT |
| assumptions | TEXT | False | False |  ; default= |
| baseline_frozen | BOOLEAN | False | False |  ; default=False |

Constraints: `year BETWEEN 1900 AND 2200`.

### `annual_revisions`

Revision V0, nguồn/run/ngày hiệu lực/lý do và đầy đủ bản đồ tháng → version bất biến.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| plan_id | INTEGER | False | False | annual_plans.id |
| number | INTEGER | False | False |  |
| source_id | INTEGER | True | False | annual_revisions.id |
| run_id | VARCHAR(36) | True | False | solver_runs.id |
| effective_date | DATE | False | False |  |
| reason | TEXT | False | False |  |
| versions | JSON | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `UNIQUE(plan_id,number)`; `UNIQUE(run_id)`.

Indexes: `ix_annual_revisions_plan_id(plan_id)`.

### `audit_logs`

Sự kiện nghiệp vụ; entity_id là định danh sự kiện, không phải FK tới mọi loại đối tượng.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| action | VARCHAR(60) | False | False |  |
| entity_id | VARCHAR(80) | False | False |  |
| payload | JSON | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |

### `business_schedules`

Trạng thái tháng V1/V2: V1 đang chọn, mốc chốt, operational revision và cờ biên. V0 chỉ dẫn xuất từ PlanningMonth.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | planning_months.id |
| v1_id | VARCHAR(36) | True | False | schedule_versions.id |
| approved_at | DATETIME | True | False |  |
| approved_by | VARCHAR(200) | True | False |  |
| revision | INTEGER | False | False |  ; default=0 |
| updated_at | DATETIME | False | False |  ; default=now |
| boundary_dirty | BOOLEAN | False | False |  ; default=False |

### `employee_monthly_settings`

Roster, tên, nhóm, ĐĐPT và công chuẩn theo tháng; là cấu hình nghiệp vụ từng kỳ.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | planning_months.id |
| employee_id | INTEGER | False | True | employees.id |
| position | INTEGER | False | False |  |
| target_credit | INTEGER | True | False |  |
| name | VARCHAR(200) | False | False |  |
| group | VARCHAR(8) | False | False |  |
| is_leader | BOOLEAN | False | False |  |

Constraints: `target_credit IS NULL OR target_credit>=0`.

### `employee_permissions`

Các khoảng cấp quyền từng ca; tổng hợp theo ngày, không tạo bản sao cho mỗi tháng.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| employee_id | INTEGER | False | False | employees.id |
| shift | INTEGER | False | False |  |
| valid_from | DATE | False | False |  |
| valid_until | DATE | True | False |  |

Constraints: `UNIQUE(employee_id,shift,valid_from)`; `shift IN (1,2,3)`.

Indexes: `ix_employee_permissions_employee_id(employee_id)`.

### `employees`

Hồ sơ định danh toàn cục; lịch tháng dùng MonthlySetting và hiệu lực đã chụp.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| name | VARCHAR(200) | False | False |  |
| group | VARCHAR(8) | False | False |  |
| is_leader | BOOLEAN | False | False |  ; default=False |
| active_from | DATE | False | False |  ; default=1900-01-01 |
| active_until | DATE | True | False |  |

Constraints: `active_until IS NULL OR active_until>=active_from`; `id>0 AND length(name)>0 AND "group" IN ('SHIFT','ADMIN')`.

### `historical_assignments`

Neo lịch sử nhập/đã truyền cho tháng. Nguồn biên tháng đã có lịch được resolver ưu tiên; snapshot giữ bản tại lần chạy.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | planning_months.id |
| employee_id | INTEGER | False | True | employees.id |
| day | DATE | False | True |  |
| code | VARCHAR(5) | False | False | work_codes.code |

### `holidays`

Các ngày lễ của tháng, không suy từ lịch quốc gia ngoài dữ liệu khai báo.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | planning_months.id |
| day | DATE | False | True |  |
| note | TEXT | False | False |  ; default= |

### `import_records`

Dấu vết nguồn/import hash và kết quả đối chiếu để import lặp không tạo dữ liệu trùng.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| digest | VARCHAR(64) | False | True |  |
| month_id | INTEGER | False | False | planning_months.id |
| report | JSON | False | False |  |

### `input_snapshots`

Đầu vào đã tổng hợp, digest, provenance và work policy bất biến.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| month_id | INTEGER | False | False | planning_months.id |
| revision | INTEGER | False | False |  |
| digest | VARCHAR(64) | False | False |  |
| payload | JSON | False | False |  |
| source_hashes | JSON | False | False |  |
| work_policy | JSON | True | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Indexes: `ix_input_snapshots_month_id(month_id)`.

### `input_state`

Bộ đếm CAS workspace, bản ghi ID 1; không đại diện cho mọi loại hiệu lực đầu vào.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| revision | INTEGER | False | False |  ; default=1 |

### `objective_scores`

Vector theo tầng tại lúc tạo version; bằng chứng tối ưu, không phải thống kê hiện hành.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| version_id | VARCHAR(36) | False | True | schedule_versions.id |
| layer | VARCHAR(30) | False | True |  |
| value | JSON | False | False |  |

### `operational_assignments`

Grid V2 có thể sửa, ghi cùng swap log và operational revision.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | business_schedules.month_id |
| employee_id | INTEGER | False | True | employees.id |
| day | DATE | False | True |  |
| code | VARCHAR(5) | False | False | work_codes.code |

### `overtime_entries`

Nhiệm vụ ngoài ca và tổng phút do người dùng khai báo; chỉ CONFIRMED mới được tính.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| employee_id | INTEGER | False | False | employees.id |
| day | DATE | False | False |  |
| description | TEXT | False | False |  |
| minutes | INTEGER | False | False |  |
| status | VARCHAR(12) | False | False |  ; default=DRAFT |
| revision | INTEGER | False | False |  ; default=1 |
| confirmed_by | VARCHAR(200) | True | False |  |
| confirmed_at | DATETIME | True | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `minutes>0 AND status IN ('DRAFT','CONFIRMED','CANCELLED')`.

Indexes: `ix_overtime_entries_day(day)`, `ix_overtime_entries_employee_id(employee_id)`.

### `overtime_policy`

Policy thêm giờ hiện hành; không tự sửa công cơ bản/công chuẩn.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| payload | JSON | False | False |  |

### `overtime_revisions`

Lịch sử bất biến của mỗi lần sửa/xác nhận/hủy nhiệm vụ.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| entry_id | VARCHAR(36) | False | False | overtime_entries.id |
| revision | INTEGER | False | False |  |
| payload | JSON | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `UNIQUE(entry_id,revision)`.

Indexes: `ix_overtime_revisions_entry_id(entry_id)`.

### `planning_months`

Tháng, profile hiện hành, giả định và hai con trỏ khác nghĩa: baseline V0/current đã áp dụng.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| year | INTEGER | False | False |  |
| month | INTEGER | False | False |  |
| annual_plan_id | INTEGER | True | False | annual_plans.id |
| rule_profile_id | INTEGER | False | False | rule_profiles.id |
| current_version_id | VARCHAR(36) | True | False | schedule_versions.id |
| baseline_version_id | VARCHAR(36) | True | False | schedule_versions.id |
| input_confirmed | BOOLEAN | False | False |  ; default=False |
| assumptions | TEXT | False | False |  ; default= |

Constraints: `UNIQUE(year,month)`; `month BETWEEN 1 AND 12`; `year BETWEEN 1900 AND 2200`.

Indexes: `ix_planning_months_annual_plan_id(annual_plan_id)`.

### `preferences`

Nguyện vọng mềm hiện hành, trọng số và ca tùy loại nguyện vọng.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| employee_id | INTEGER | False | False | employees.id |
| day | DATE | False | False |  |
| kind | VARCHAR(20) | False | False |  |
| shift | INTEGER | True | False |  |
| weight | INTEGER | False | False |  |

Constraints: `(kind IN ('PREFER_SHIFT','AVOID_SHIFT') AND shift IN (1,2,3)) OR (kind IN ('PREFER_OFF','PREFER_WORK') AND shift IS NULL)`; `UNIQUE(employee_id,day)`; `weight BETWEEN 1 AND 10`.

Indexes: `ix_preferences_day(day)`.

### `request_revisions`

Lịch sử nội dung/trạng thái yêu cầu và việc áp dụng/hủy.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| request_id | VARCHAR(36) | False | False | requests.id |
| revision | INTEGER | False | False |  |
| payload | JSON | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `UNIQUE(request_id,revision)`.

Indexes: `ix_request_revisions_request_id(request_id)`.

### `requests`

Nội dung và trạng thái yêu cầu hiện tại; chỉ một yêu cầu hoạt động mỗi người/ngày.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| employee_id | INTEGER | False | False | employees.id |
| day | DATE | False | False |  |
| code | VARCHAR(5) | False | False | work_codes.code |
| reason | TEXT | False | False |  ; default= |
| status | VARCHAR(12) | False | False |  |
| revision | INTEGER | False | False |  ; default=1 |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `status IN ('DRAFT','SUBMITTED','APPROVED','APPLIED','REJECTED','CANCELLED')`.

Indexes: `ix_requests_day(day)`, `ix_requests_employee_id(employee_id)`, `UNIQUE uq_request_active_cell(employee_id,day) WHERE status NOT IN ('REJECTED','CANCELLED')`.

### `rule_profiles`

Cấu hình phiên bản bất biến của tháng, kèm chính sách kiểm tra giờ phi ca.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| name | VARCHAR(150) | False | False |  |
| revision | INTEGER | False | False |  |
| rules | JSON | False | False |  |
| work_policy | JSON | True | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `UNIQUE(name,revision)`; `revision>0`.

### `schedule_assignments`

Toàn bộ grid của version, một mã/người/ngày; lịch sử không bị update/delete.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| version_id | VARCHAR(36) | False | True | schedule_versions.id |
| employee_id | INTEGER | False | True | employees.id |
| day | DATE | False | True |  |
| code | VARCHAR(5) | False | False | work_codes.code |

Constraints: `code IN ('1','2','3','OFF','CT','DT','BKD','T')`.

Indexes: `ix_assignment_date_employee(day,employee_id)`.

### `schedule_changes`

Chênh lệch cells của một version so lịch tham chiếu, phục vụ hậu kiểm.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| version_id | VARCHAR(36) | False | False | schedule_versions.id |
| employee_id | INTEGER | False | False | employees.id |
| day | DATE | False | False |  |
| before | VARCHAR(5) | False | False | work_codes.code |
| after | VARCHAR(5) | False | False | work_codes.code |

Indexes: `ix_schedule_changes_version_id(version_id)`.

### `schedule_locks`

Ô người/ngày được người quản lý khóa cho các lần sửa tiếp theo.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | planning_months.id |
| employee_id | INTEGER | False | True | employees.id |
| day | DATE | False | True |  |
| reason | TEXT | False | False |  ; default= |

### `schedule_versions`

Phiên bản lịch, parent, snapshot, nguồn, trạng thái và proof; không chứa bản tổng công thứ hai.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| month_id | INTEGER | False | False | planning_months.id |
| parent_version_id | VARCHAR(36) | True | False | schedule_versions.id |
| annual_baseline_id | VARCHAR(36) | True | False | schedule_versions.id |
| snapshot_id | VARCHAR(36) | False | False | input_snapshots.id |
| status | VARCHAR(12) | False | False |  ; default=DRAFT |
| source | VARCHAR(30) | False | False |  |
| proof | JSON | False | False |  ; default=dict |
| validation_status | VARCHAR(20) | False | False |  |
| input_revision | INTEGER | False | False |  |
| confirmed_at | DATETIME | True | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Constraints: `status IN ('DRAFT','PLANNED','PUBLISHED','ACTUAL')`.

Indexes: `ix_schedule_versions_month_id(month_id)`.

### `shift_types`

Tên/định danh ba ca; giờ ca thuộc cấu hình RuleProfile, không nằm ở đây.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| code | VARCHAR(5) | False | True | work_codes.code |
| name | VARCHAR(100) | False | False |  |

### `solver_runs`

Job bền vững: input refs, options, trạng thái, log, cancellation và candidate/result refs.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| scope_key | VARCHAR(50) | False | False |  |
| month_id | INTEGER | True | False | planning_months.id |
| annual_plan_id | INTEGER | True | False | annual_plans.id |
| mode | VARCHAR(12) | False | False |  |
| status | VARCHAR(20) | False | False |  ; default=QUEUED |
| revision | INTEGER | False | False |  |
| options | JSON | False | False |  |
| snapshots | JSON | False | False |  |
| result | JSON | True | False |  |
| error | TEXT | True | False |  |
| log | TEXT | False | False |  ; default= |
| stage | VARCHAR(150) | False | False |  ; default=Chờ worker |
| cancel_requested | BOOLEAN | False | False |  ; default=False |
| created_at | DATETIME | False | False |  ; default=now |
| started_at | DATETIME | True | False |  |
| finished_at | DATETIME | True | False |  |

Indexes: `UNIQUE uq_active_job_scope(scope_key) WHERE status IN ('QUEUED','RUNNING','CANCELLING')`.

### `staffing_demands`

Số người cần đúng cho mỗi ngày/ca; thắng giá trị mặc định khi tổng hợp input.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| month_id | INTEGER | False | True | planning_months.id |
| day | DATE | False | True |  |
| shift | INTEGER | False | True |  |
| count | INTEGER | False | False |  |

Constraints: `shift IN (1,2,3) AND count>=0`.

### `swap_logs`

Giao dịch đổi ca bất biến, thay đổi cells, người khai báo/đồng thuận và báo cáo kiểm tra.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| month_id | INTEGER | False | False | business_schedules.month_id |
| actor | VARCHAR(200) | False | False |  |
| consent | JSON | False | False |  |
| reason | TEXT | False | False |  ; default= |
| changes | JSON | False | False |  |
| before_revision | INTEGER | False | False |  |
| after_revision | INTEGER | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Indexes: `ix_swap_logs_month_id(month_id)`.

### `v1_publications`

Tham chiếu bất biến mỗi lần công bố dự kiến V1; không phải mốc chốt.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| month_id | INTEGER | False | False | planning_months.id |
| version_id | VARCHAR(36) | False | False | schedule_versions.id |
| input_revision | INTEGER | False | False |  |
| published_at | DATETIME | False | False |  ; default=now |

Constraints: `UNIQUE(month_id,version_id)`.

Indexes: `ix_v1_publications_month_id(month_id)`.

### `v1_reopens`

Hồ sơ mở lại V1, V2/swap cutoff cũ và version chốt thay thế sau này.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | VARCHAR(36) | False | True |  |
| month_id | INTEGER | False | False | business_schedules.month_id |
| source_version_id | VARCHAR(36) | False | False | schedule_versions.id |
| draft_version_id | VARCHAR(36) | False | False | schedule_versions.id |
| source_approved_at | DATETIME | False | False |  |
| source_approved_by | VARCHAR(200) | False | False |  |
| old_operational_revision | INTEGER | False | False |  |
| operational_snapshot | JSON | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |
| finalized_version_id | VARCHAR(36) | True | False | schedule_versions.id |
| finalized_at | DATETIME | True | False |  |

Indexes: `ix_v1_reopens_month_id(month_id)`.

### `validation_results`

Báo cáo Independent Validator lưu với phiên bản.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| id | INTEGER | False | True |  |
| version_id | VARCHAR(36) | False | False | schedule_versions.id |
| payload | JSON | False | False |  |
| created_at | DATETIME | False | False |  ; default=now |

Indexes: `ix_validation_results_version_id(version_id)`.

### `work_codes`

Danh mục mã/FK và công cơ bản, đối chiếu định nghĩa dùng chung.

| Column | Type | Nullable | PK | FK / default |
|---|---|---|---|---|
| code | VARCHAR(5) | False | True |  |
| credit | INTEGER | False | False |  |

Constraints: `code IN ('1','2','3','OFF','CT','DT','BKD','T')`.

