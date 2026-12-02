# Module inventory

Generated from tracked/untracked source (gitignore respected), including nested and dynamic imports. Read/write ownership is explained in DATABASE and ARCHITECTURE; model names here are direct AST references, not a complete transitive query trace.

Cycles: `[]`.

## `autoshift5/__init__.py`

AutoShift 5 application layer. The 4.9 core remains byte-for-byte intact.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `autoshift5/__main__.py`

See public functions and callers below.

- Imports: `alembic`, `alembic.command`, `alembic.config`, `alembic.config.Config`, `argparse`, `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.ROOT`, `autoshift5.db.backup`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.importer`, `autoshift5.importer.import_legacy`, `autoshift5.migration_service`, `autoshift5.migration_service.upgrade_database`, `json`, `pathlib`, `pathlib.Path`.
- Callers: .
- Direct model references: .
- Functions: .

## `autoshift5/admin_support.py`

Shared dated permissions, immutable solver capture and live conflict warnings.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.deserialize`, `autoshift5.domain.now`, `autoshift5.input_data`, `autoshift5.input_data.admin_support_configured`, `autoshift5.input_data.attach_admin_support`, `autoshift5.input_data.support_configuration`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.version_frames`, `autoshift5.schemas`, `autoshift5.schemas.Revision`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.admin_support_allowed`, `core.data.effective_staff.employee_on`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `pydantic`, `pydantic.StrictBool`, `sqlalchemy`, `sqlalchemy.select`, `types`, `types.SimpleNamespace`.
- Callers: `autoshift5.api`, `autoshift5.business`, `autoshift5.replan`, `tests.test_admin_support`, `tests.test_read_views`.
- Direct model references: `AdminSupportDefault`, `AdminSupportException`, `BusinessSchedule`, `Employee`, `MonthlySetting`, `OperationalAssignment`, `PlanningMonth`.
- Routes: [['GET', '/api/admin-support'], ['PUT', '/api/employees/{employee_id}/admin-support'], ['POST', '/api/admin-support/exceptions'], ['PUT', '/api/admin-support/exceptions/{exception_id}'], ['DELETE', '/api/admin-support/exceptions/{exception_id}']].
- Functions: `view:30`, `conflicts:42`, `response:78`, `save_default:88`, `save_exception:98`, `remove_exception:118`, `register:126`, `read:128`, `default:132`, `create:135`, `edit:138`, `remove:141`.

## `autoshift5/annual.py`

Rolling-horizon inputs, atomic V0 acceptance and cumulative statistics.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_length`, `autoshift5.domain.now`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_versions_current`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.annual_report`, `autoshift5.overtime.attach`, `autoshift5.replan`, `autoshift5.replan.record_initial`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.shift_start`, `autoshift5.validation.short_events`, `autoshift5.validation.validate_month`, `autoshift5.year_metrics`, `autoshift5.year_metrics.YearMetrics`, `autoshift5.year_metrics.weekend_records`, `collections`, `collections.Counter`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_windows`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.func`, `sqlalchemy.select`, `types`, `types.SimpleNamespace`.
- Callers: `autoshift5.api`, `autoshift5.reporting`, `scripts.benchmark_annual`, `scripts.benchmark_business`, `tests.test_overtime`, `tests.test_v50`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: `AnnualPlan`, `Demand`, `HistoricalAssignment`, `InputSnapshot`, `MonthlySetting`, `Permission`, `PlanningMonth`, `Request`, `RequestRevision`, `RuleProfile`, `ScheduleChange`, `ScheduleVersion`.
- Functions: `create_plan:17`, `confirm_plan:61`, `annual_statistics:111`.

## `autoshift5/annual_fairness.py`

Final rolling-horizon fairness tier, after all active monthly quality scores. Compares only employees with the same group, shift permissions and target credit. It never participates ahead of REPAIR's stability tiers.

- Imports: `autoshift5.domain`, `autoshift5.domain.numeric`, `autoshift5.quality_model`, `autoshift5.quality_model.quality_terms`, `autoshift5.validation`, `autoshift5.validation.short_events`, `autoshift5.validation.validate_month`, `collections`, `collections.Counter`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `datetime`, `datetime.timedelta`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `time`, `time.perf_counter`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `autoshift5.worker`.
- Direct model references: `add`, `add_hint`, `add_max_equality`, `add_min_equality`, `clear_hints`, `minimize`, `new_bool_var`, `new_int_var`.
- Functions: `eligibility_record:24`, `fairness_group:30`, `counts_for:34`, `fairness_key:52`, `refine_annual:64`, `both:79`, `x:90`, `off:91`.

## `autoshift5/api.py`

Local-only FastAPI transport. Business decisions stay in the service layer.

- Imports: `asyncio`, `autoshift5`, `autoshift5.admin_support`, `autoshift5.admin_support.register`, `autoshift5.annual`, `autoshift5.annual.annual_statistics`, `autoshift5.annual.confirm_plan`, `autoshift5.annual.create_plan`, `autoshift5.business_api`, `autoshift5.business_api.register`, `autoshift5.cascade_service`, `autoshift5.cascade_service.confirm_cascade`, `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.ROOT`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.Unsupported`, `autoshift5.domain.canonical`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_gaps`, `autoshift5.domain.now`, `autoshift5.downloads`, `autoshift5.downloads.directory`, `autoshift5.downloads.discard_expired`, `autoshift5.downloads.response`, `autoshift5.importer`, `autoshift5.importer.import_legacy`, `autoshift5.jobs`, `autoshift5.jobs.JobManager`, `autoshift5.models`, `autoshift5.overtime_api`, `autoshift5.overtime_api.register`, `autoshift5.replan_api`, `autoshift5.replan_api.register`, `autoshift5.reporting`, `autoshift5.reporting.export_annual`, `autoshift5.reporting.export_version`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.repository.validation_for`, `autoshift5.schemas`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.year_clear`, `autoshift5.year_clear.clear_year`, `autoshift5.year_clear.preview_clear`, `contextlib`, `contextlib.asynccontextmanager`, `fastapi`, `fastapi.FastAPI`, `fastapi.HTTPException`, `fastapi.Request`, `fastapi.middleware.cors`, `fastapi.middleware.cors.CORSMiddleware`, `fastapi.responses`, `fastapi.responses.FileResponse`, `fastapi.responses.JSONResponse`, `fastapi.responses.StreamingResponse`, `fastapi.staticfiles`, `fastapi.staticfiles.StaticFiles`, `json`, `os`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.exc.OperationalError`, `sqlalchemy.select`, `starlette.middleware.trustedhost`, `starlette.middleware.trustedhost.TrustedHostMiddleware`, `validator.quality`, `validator.quality.validate_quality`, `validator.working_time`, `validator.working_time.parse_work_policy`.
- Callers: `scripts.benchmark_api`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_cascade`, `tests.test_job_recovery`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: `AnnualPlan`, `AuditLog`, `Employee`, `InputSnapshot`, `MonthlySetting`, `PlanningMonth`, `Preference`, `Request`, `RequestRevision`, `RuleProfile`, `ScheduleVersion`, `SolverRun`.
- Routes: [['GET', '/api/health'], ['POST', '/api/import'], ['GET', '/api/months'], ['GET', '/api/months/{month_id}/calendar'], ['GET', '/api/months/{month_id}/inputs'], ['GET', '/api/employees'], ['PUT', '/api/employees'], ['DELETE', '/api/months/{month_id}/employees/{employee_id}'], ['GET', '/api/requests'], ['POST', '/api/requests/batch'], ['POST', '/api/requests/{request_id}/status'], ['GET', '/api/requests/{request_id}/revisions'], ['PUT', '/api/preferences'], ['DELETE', '/api/preferences/{preference_id}'], ['GET', '/api/preferences'], ['GET', '/api/months/{month_id}/rules'], ['PUT', '/api/months/{month_id}/rules'], ['PUT', '/api/months/{month_id}/configuration'], ['PUT', '/api/months/{month_id}/validation-work-policy'], ['PUT', '/api/locks'], ['POST', '/api/jobs'], ['GET', '/api/jobs'], ['GET', '/api/jobs/{job_id}'], ['POST', '/api/jobs/{job_id}/cancel'], ['POST', '/api/jobs/{job_id}/confirm'], ['GET', '/api/jobs/{job_id}/events'], ['POST', '/api/versions/{version_id}/validate'], ['GET', '/api/versions/{version_id}/snapshot'], ['GET', '/api/versions/compare'], ['POST', '/api/versions/{version_id}/confirm'], ['POST', '/api/versions/{version_id}/edit'], ['POST', '/api/versions/{version_id}/restore'], ['GET', '/api/versions/{version_id}/export'], ['GET', '/api/annual-plans'], ['POST', '/api/annual-plans'], ['GET', '/api/annual-plans/{plan_id}'], ['GET', '/api/annual-plans/{plan_id}/clear-preview'], ['POST', '/api/annual-plans/{plan_id}/clear'], ['POST', '/api/annual-plans/{plan_id}/confirm'], ['GET', '/api/annual-plans/{plan_id}/export'], ['GET', '/api/audit'], ['GET', '/{path:path}']].
- Functions: `create_app:29`, `lifespan:35`, `local_origin:59`, `conflict:65`, `unsupported:68`, `bad_input:71`, `integrity:74`, `busy:77`, `health:81`, `import_input:85`, `months:89`, `calendar:92`, `inputs:96`, `employees:100`, `employee:105`, `remove_employee:108`, `requests:120`, `request_batch:123`, `request_status:126`, `request_revisions:130`, `preference:136`, `delete_preference:139`, `preferences:147`, `rules:152`, `set_rules:155`, `set_calendar:158`, `validation_work_policy:161`, `lock:177`, `enqueue:180`, `jobs:186`, `job:189`, `cancel:192`, `confirm_linked:195`, `events:200`, `validate:216`, `get_snapshot:235`, `compare:241`, `confirm:244`, `edit:247`, `restore:250`, `export:253`, `plans:258`, `create_annual:263`, `annual:266`, `clear_preview:269`, `clear_annual:274`, `accept_annual:282`, `export_plan:286`, `audit_history:291`, `frontend:298`, `stream:202`.

## `autoshift5/bootstrap.py`

Import the original workbook once; existing SQLite data always wins.

- Imports: `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.ROOT`, `autoshift5.db.make_engine`, `autoshift5.importer`, `autoshift5.importer.import_legacy`, `autoshift5.models`, `autoshift5.models.PlanningMonth`, `autoshift5.services`, `autoshift5.services.Service`, `sqlalchemy`, `sqlalchemy.func`, `sqlalchemy.select`.
- Callers: .
- Direct model references: .
- Functions: .

## `autoshift5/business.py`

Business V0/V1/V2 lifecycle. No optimizer or model expressions in swap validation.

- Imports: `autoshift5`, `autoshift5.admin_support`, `autoshift5.admin_support.attach`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.changed_cells`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_length`, `autoshift5.domain.now`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_versions_current`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.breakdown`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.schedule_sources.boundary_history`, `autoshift5.schedule_sources.current_recovery`, `autoshift5.schedule_sources.hard_history_days`, `autoshift5.schedule_sources.ledger_versions`, `autoshift5.schedule_sources.metric_context`, `autoshift5.schedule_sources.operational_codes`, `autoshift5.schedule_sources.read_lifecycle`, `autoshift5.schedule_sources.repair_reference`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.shift_start`, `autoshift5.year_metrics`, `autoshift5.year_metrics.weekend_records`, `collections`, `collections.Counter`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`, `validator.quality`, `validator.quality.validate_quality`.
- Callers: `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.publications`, `autoshift5.reopening`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.services`, `autoshift5.version_service`, `scripts.benchmark_business`, `scripts.seed_admin_support_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_work_time_toggle`.
- Direct model references: `BusinessSchedule`, `InputSnapshot`, `OperationalAssignment`, `PlanningMonth`, `Request`, `RequestRevision`, `ScheduleLock`, `ScheduleVersion`, `SwapLog`.
- Functions: `lifecycle:20`, `approved_guard:30`, `rejection_message:36`, `draft_saved:43`, `frame:52`, `check_grid:83`, `validate_proposal:114`, `approve:138`, `swap:179`, `metrics:224`.

## `autoshift5/business_api.py`

Local-only transport for V0/V1/V2. Actor/consent are declarations, not authentication.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.downloads`, `autoshift5.downloads.directory`, `autoshift5.downloads.response`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_versions_current`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.annual_report`, `autoshift5.publications`, `autoshift5.publications.latest`, `autoshift5.publications.publish`, `autoshift5.publications.selected_version`, `autoshift5.reopening`, `autoshift5.reopening.preview`, `autoshift5.reopening.reopen`, `autoshift5.repository`, `autoshift5.repository.require`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.current_recovery`, `autoshift5.schedule_sources.version_frames`, `autoshift5.schemas`, `autoshift5.schemas.CellEdit`, `autoshift5.schemas.Revision`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `collections`, `collections.defaultdict`, `core.data.effective_staff`, `core.data.effective_staff.calendar_states`, `core.reporting.excel_report`, `core.reporting.excel_report.write_full_report`, `datetime`, `datetime.date`, `fastapi`, `fastapi.FastAPI`, `fastapi.responses`, `fastapi.responses.FileResponse`, `pydantic`, `pydantic.BaseModel`, `pydantic.Field`, `sqlalchemy`, `sqlalchemy.select`, `sqlalchemy.update`, `typing`, `typing.Literal`, `uuid`, `uuid.uuid4`, `validator.quality`, `validator.quality.validate_quality`.
- Callers: `autoshift5.api`, `scripts.benchmark_business`, `scripts.seed_admin_support_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_work_time_toggle`.
- Direct model references: `BusinessSchedule`, `PlanningMonth`, `ScheduleVersion`, `State`, `SwapLog`, `V1Publication`, `V1Reopen`.
- Routes: [['GET', '/api/business/months/{month_id}/export'], ['GET', '/api/business/months/{month_id}'], ['POST', '/api/business/months/{month_id}/draft'], ['POST', '/api/business/months/{month_id}/approve'], ['GET', '/api/business/months/{month_id}/reopen-preview'], ['POST', '/api/business/months/{month_id}/reopen'], ['GET', '/api/business/months/{month_id}/recovery/{recovery_id}'], ['POST', '/api/business/months/{month_id}/publish-preliminary'], ['POST', '/api/business/months/{month_id}/swap-preview'], ['POST', '/api/business/months/{month_id}/swap'], ['GET', '/api/business/months/{month_id}/swaps'], ['GET', '/api/business/years/{year}']].
- Functions: `register:43`, `export:45`, `calendar:61`, `draft:111`, `approve:126`, `reopen_preview:129`, `reopen:134`, `recovery_archive:139`, `publish_preliminary:146`, `preview:151`, `swap:154`, `logs:157`, `year_metrics:163`.

## `autoshift5/cascade.py`

Expand a linked repair window; validate every candidate independently.

- Imports: `autoshift5.cascade_model`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_model.physical_previous`, `autoshift5.cascade_model.previous_with`, `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.changed_cells`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.short_events`, `autoshift5.validation.validate_month`, `autoshift5.validation.validate_repair`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.field`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `threading`, `threading.Event`, `threading.Thread`, `time`, `time.perf_counter`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `autoshift5.cascade_worker`, `autoshift5.overtime_balance`, `autoshift5.repair_balance`, `autoshift5.replan`, `autoshift5.replan_worker`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `tests.test_cascade`, `tests.test_repair_balance`.
- Direct model references: .
- Functions: `inspect_candidate:23`, `_key:77`, `solve_cascade:85`, `watch_cancel:121`.

## `autoshift5/cascade_model.py`

Linked month CP-SAT model. Existing monthly business builders stay intact.  Only history-dependent constraints/objectives need linked expressions instead of constants. The original window definitions and independent scorers are used. No database or HTTP access occurs here.

- Imports: `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.Unsupported`, `autoshift5.domain.assert_grid`, `autoshift5.domain.history_length`, `autoshift5.repair`, `autoshift5.repair.full_code_variables`, `autoshift5.repair.indicator_difference`, `autoshift5.validation`, `autoshift5.validation.cell_weight`, `autoshift5.validation.frozen_cell`, `autoshift5.validation.shift_start`, `autoshift5.validation.short_events`, `collections`, `collections.defaultdict`, `core.constraints.admin_constraints`, `core.constraints.admin_constraints.add_admin_constraints`, `core.constraints.admin_constraints.add_all_request_constraints`, `core.constraints.admin_constraints.add_workforce_objective`, `core.constraints.credit_constraints`, `core.constraints.credit_constraints.add_demand_constraints`, `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.engine.engine_config`, `core.engine.engine_config.STAGES`, `core.model.model_builder`, `core.model.model_builder.ScheduleModel`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.add_day_balance_v2`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.known_windows`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.preference_constraints`, `core.objectives.preference_constraints.add_preferences`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `core.validation.sequence_checks`, `core.validation.sequence_checks.sequence_limits`, `core.validation.transition_checks`, `core.validation.transition_checks.forbidden_pairs`, `core.validation.transition_checks.gap_minutes`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.replace`, `datetime`, `datetime.timedelta`, `ortools.sat.python`, `ortools.sat.python.cp_model`.
- Callers: `autoshift5.cascade`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.overtime`, `autoshift5.overtime_balance`, `autoshift5.repair_balance`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_objectives`, `autoshift5.replan_worker`, `autoshift5.worker`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `scripts.benchmark_replan`, `tests.test_cascade`, `tests.test_effective_inputs`, `tests.test_overtime`, `tests.test_repair_balance`, `tests.test_year_balance`.
- Direct model references: `add`, `add_abs_equality`, `new_int_var`.
- Functions: `previous_with:53`, `physical_previous:63`, `__init__:74`, `root_allowed:126`, `code:130`, `eq:137`, `work:146`, `both:150`, `total:156`, `maximum:159`, `gap:165`, `_sequences:171`, `_quality:192`, `_rest:204`, `_rotation:219`, `_repair_terms:241`, `eq:174`, `worked:177`.

## `autoshift5/cascade_service.py`

Capture a linked window and atomically approve its immutable versions.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.approved_guard`, `autoshift5.business.lifecycle`, `autoshift5.cascade_model`, `autoshift5.cascade_model.physical_previous`, `autoshift5.cascade_model.previous_with`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_gaps`, `autoshift5.domain.now`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.KEY`, `autoshift5.input_dependencies.assert_job_current`, `autoshift5.input_dependencies.capture`, `autoshift5.models`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.capture_context`, `autoshift5.repository`, `autoshift5.repository.align_reference`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.shift_start`, `autoshift5.validation.validate_month`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.overtime`, `core.data.overtime.enabled`, `datetime`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.select`, `sqlalchemy.update`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.api`, `autoshift5.services`, `tests.test_cascade`, `tests.test_effective_inputs`, `tests.test_overtime`, `tests.test_repair_balance`, `tests.test_year_balance`.
- Direct model references: `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `Request`, `RequestRevision`, `RuleProfile`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`, `State`.
- Functions: `enqueue_cascade:15`, `confirm_cascade:77`.

## `autoshift5/cascade_worker.py`

Durable linked-month job: solve outside transactions, save all or none.

- Imports: `autoshift5`, `autoshift5.cascade`, `autoshift5.cascade.solve_cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Cancelled`, `autoshift5.domain.Conflict`, `autoshift5.domain.NoSolution`, `autoshift5.domain.changed_cells`, `autoshift5.domain.deserialize`, `autoshift5.domain.now`, `autoshift5.domain.serialize`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_job_current`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair_balance`, `autoshift5.repair_balance.balanced_proof`, `autoshift5.repair_balance.refine_repair`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.hydrate`, `autoshift5.repository`, `autoshift5.repository.align_reference`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.year_balance`, `autoshift5.year_balance.balance_year`, `core.data.overtime`, `core.data.overtime.enabled`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `sqlalchemy`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.update`, `time`, `time.perf_counter`, `traceback`.
- Callers: `autoshift5.worker`.
- Direct model references: `InputSnapshot`, `PlanningMonth`, `Request`, `ScheduleVersion`, `SolverRun`, `State`.
- Functions: `execute_cascade:19`, `cancelled:67`, `emit:71`.

## `autoshift5/db.py`

See public functions and callers below.

- Imports: `autoshift5.db_guards`, `autoshift5.db_guards.install_guards`, `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.Conflict`, `autoshift5.domain.canonical`, `autoshift5.models`, `autoshift5.models.AuditLog`, `autoshift5.models.Base`, `autoshift5.models.ShiftType`, `autoshift5.models.State`, `autoshift5.models.WorkCode`, `contextlib`, `contextlib.closing`, `contextlib.contextmanager`, `core.data.work_codes`, `core.data.work_codes.WORK_CREDIT`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.create_engine`, `sqlalchemy.event`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.select`, `sqlalchemy.update`, `sqlite3`.
- Callers: `autoshift5.__main__`, `autoshift5.admin_support`, `autoshift5.annual`, `autoshift5.api`, `autoshift5.bootstrap`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.downloads`, `autoshift5.importer`, `autoshift5.input_dependencies`, `autoshift5.jobs`, `autoshift5.migration_service`, `autoshift5.overtime`, `autoshift5.overtime_api`, `autoshift5.publications`, `autoshift5.reopening`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_worker`, `autoshift5.repository`, `autoshift5.services`, `autoshift5.validation_policy`, `autoshift5.worker`, `autoshift5.year_clear`, `autoshift5.year_service`, `migrations.env`, `migrations.versions.0001_autoshift5`, `migrations.versions.0002_business_lifecycle`, `migrations.versions.0004_v1_publications`, `migrations.versions.0005_v1_reopens`, `migrations.versions.0006_annual_revisions`, `migrations.versions.0007_overtime`, `migrations.versions.0008_admin_support`, `scripts.benchmark_annual`, `scripts.benchmark_api`, `scripts.benchmark_business`, `scripts.benchmark_replan`, `scripts.check_cascade_copy`, `scripts.check_database`, `scripts.integration_december`, `scripts.seed_admin_support_e2e`, `scripts.seed_business_e2e`, `scripts.seed_replan_e2e`, `scripts.upgrade_business`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_cascade`, `tests.test_input_dependencies`, `tests.test_refactor_architecture`, `tests.test_refactor_database`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: .
- Functions: `make_engine:16`, `initialize:34`, `revision:52`, `bump:56`, `audit:66`, `backup:70`, `connect:21`, `begin:29`.

## `autoshift5/db_guards.py`

SQLite integrity and immutable-history guards, also safe at old migration heads.

- Imports: .
- Callers: `autoshift5.db`, `migrations.versions.0009_schedule_sources`.
- Direct model references: .
- Functions: `install_guards:4`.

## `autoshift5/domain.py`

Portable snapshots and full-code schedules; no persistence or HTTP dependencies.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.data.work_codes`, `core.data.work_codes.CODES`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.asdict`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.timedelta`, `datetime.timezone`, `hashlib`, `hashlib.sha256`, `json`.
- Callers: `autoshift5.admin_support`, `autoshift5.annual`, `autoshift5.annual_fairness`, `autoshift5.api`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.db`, `autoshift5.importer`, `autoshift5.input_data`, `autoshift5.input_dependencies`, `autoshift5.jobs`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.provenance`, `autoshift5.publications`, `autoshift5.reopening`, `autoshift5.repair`, `autoshift5.repair_balance`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_objectives`, `autoshift5.replan_worker`, `autoshift5.reporting`, `autoshift5.repository`, `autoshift5.serialization`, `autoshift5.services`, `autoshift5.validation`, `autoshift5.validation_policy`, `autoshift5.version_service`, `autoshift5.worker`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `autoshift5.year_clear`, `autoshift5.year_service`, `scripts.benchmark_business`, `scripts.benchmark_refactor`, `scripts.check_database`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_cascade`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_repair_balance`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: .
- Functions: `now:30`, `canonical:34`, `digest:38`, `serialize:42`, `deserialize:51`, `history_length:59`, `history_gaps:64`, `assert_grid:70`, `numeric:76`, `changed_cells:80`, `__init__:21`, `__init__:92`.

## `autoshift5/downloads.py`

HTTP-generated files only; durable CLI exports and backups are untouched.

- Imports: `autoshift5.db`, `autoshift5.db.ROOT`, `fastapi.responses`, `fastapi.responses.FileResponse`, `pathlib`, `pathlib.Path`, `starlette.background`, `starlette.background.BackgroundTask`, `time`, `time.time`.
- Callers: `autoshift5.api`, `autoshift5.business_api`, `autoshift5.overtime_api`, `autoshift5.replan_api`.
- Direct model references: .
- Functions: `directory:11`, `discard_expired:16`, `response:25`.

## `autoshift5/importer.py`

Strict, transactional, idempotent import. Never writes original files.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.canonical`, `autoshift5.domain.history_gaps`, `autoshift5.domain.serialize`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.asdict`, `datetime`, `datetime.date`, `hashlib`, `hashlib.sha256`, `openpyxl`, `openpyxl.load_workbook`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`, `validator.excel_schedule`, `validator.excel_schedule.read_schedule`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`.
- Callers: `autoshift5.__main__`, `autoshift5.api`, `autoshift5.bootstrap`, `tests.test_v50`.
- Direct model references: `AnnualPlan`, `Demand`, `Employee`, `HistoricalAssignment`, `Holiday`, `ImportRecord`, `MonthlySetting`, `Permission`, `PlanningMonth`, `Preference`, `Request`, `RequestRevision`, `RuleProfile`.
- Functions: `inspect_workbook:27`, `import_legacy:48`, `ordered:119`.

## `autoshift5/input_data.py`

Assemble current month inputs from authoritative tables; no application workflows.

- Imports: `autoshift5`, `autoshift5.domain`, `autoshift5.domain.history_length`, `autoshift5.models`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_history`, `autoshift5.schedule_sources.codes_for`, `autoshift5.schedule_sources.require`, `autoshift5.validation`, `autoshift5.validation.shift_start`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.data.overtime`, `core.data.overtime.DEFAULT_POLICY`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.objectives.preference_checks.validate_preferences`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.orm`, `sqlalchemy.orm.Session`, `sqlalchemy.select`, `validator.hard_rules`, `validator.hard_rules.config_result`, `validator.result`, `validator.result.Status`.
- Callers: `autoshift5.admin_support`, `autoshift5.input_dependencies`, `autoshift5.overtime`, `autoshift5.repository`, `autoshift5.year_service`.
- Direct model references: `AdminSupportDefault`, `AdminSupportException`, `Demand`, `HistoricalAssignment`, `Holiday`, `MonthlySetting`, `OvertimeEntry`, `OvertimePolicy`, `Permission`, `PlanningMonth`, `Preference`, `Request`, `RuleProfile`.
- Functions: `admin_support_configured:19`, `support_configuration:24`, `attach_admin_support:36`, `current_overtime_policy:44`, `captured_overtime_entries:49`, `attach_overtime:54`, `load_month:62`, `align_reference:123`.

## `autoshift5/input_dependencies.py`

Separate input validity from the workspace compare-and-swap counter.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.domain.digest`, `autoshift5.domain.serialize`, `autoshift5.input_data`, `autoshift5.input_data.attach_overtime`, `autoshift5.input_data.current_overtime_policy`, `autoshift5.input_data.load_month`, `autoshift5.models`, `autoshift5.provenance`, `autoshift5.provenance.application_sources`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.schedule_sources.operational_codes`, `autoshift5.schedule_sources.require`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `datetime`, `datetime.date`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.select`.
- Callers: `autoshift5.annual`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.publications`, `autoshift5.replan`, `autoshift5.replan_worker`, `autoshift5.repository`, `autoshift5.services`, `autoshift5.worker`, `autoshift5.year_service`, `tests.test_input_dependencies`.
- Direct model references: `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `RuleProfile`, `ScheduleLock`, `ScheduleVersion`.
- Functions: `_data:16`, `_hash_data:27`, `capture:33`, `for_snapshot:68`, `assert_current:77`, `assert_job_current:89`, `assert_versions_current:97`.

## `autoshift5/jobs.py`

Own only processes launched by this server; cancel without touching unrelated PIDs.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.domain`, `autoshift5.domain.now`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.require`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.select`, `subprocess`, `sys`, `threading`.
- Callers: `autoshift5.api`, `tests.test_job_recovery`.
- Direct model references: `SolverRun`.
- Functions: `__init__:14`, `launch:20`, `_watch:33`, `cancel:44`, `recover:60`, `shutdown:66`.

## `autoshift5/migration_service.py`

One backed-up, verified path for SQLite upgrades; no destructive downgrade.

- Imports: `alembic`, `alembic.command`, `alembic.config`, `alembic.config.Config`, `alembic.script`, `alembic.script.ScriptDirectory`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.backup`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `contextlib`, `contextlib.closing`, `hashlib`, `pathlib`, `pathlib.Path`, `sqlite3`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.__main__`, `scripts.benchmark_api`, `scripts.upgrade_business`, `tests.test_refactor_database`.
- Direct model references: .
- Functions: `inventory:13`, `upgrade_database:25`.

## `autoshift5/models.py`

Normalized SQLAlchemy 2 schema. Assignments are rows, snapshots are inputs.

- Imports: `autoshift5.domain`, `autoshift5.domain.now`, `datetime`, `datetime.date`, `datetime.datetime`, `sqlalchemy`, `sqlalchemy.Boolean`, `sqlalchemy.CheckConstraint`, `sqlalchemy.Date`, `sqlalchemy.DateTime`, `sqlalchemy.ForeignKey`, `sqlalchemy.Index`, `sqlalchemy.Integer`, `sqlalchemy.JSON`, `sqlalchemy.String`, `sqlalchemy.Text`, `sqlalchemy.UniqueConstraint`, `sqlalchemy.orm`, `sqlalchemy.orm.DeclarativeBase`, `sqlalchemy.orm.Mapped`, `sqlalchemy.orm.mapped_column`, `sqlalchemy.orm.relationship`, `sqlalchemy.text`.
- Callers: `autoshift5.admin_support`, `autoshift5.annual`, `autoshift5.api`, `autoshift5.bootstrap`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.db`, `autoshift5.importer`, `autoshift5.input_data`, `autoshift5.input_dependencies`, `autoshift5.jobs`, `autoshift5.overtime`, `autoshift5.overtime_api`, `autoshift5.publications`, `autoshift5.reopening`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_objectives`, `autoshift5.replan_worker`, `autoshift5.reporting`, `autoshift5.repository`, `autoshift5.schedule_sources`, `autoshift5.services`, `autoshift5.validation_policy`, `autoshift5.version_service`, `autoshift5.worker`, `autoshift5.year_clear`, `autoshift5.year_service`, `migrations.env`, `scripts.benchmark_annual`, `scripts.benchmark_business`, `scripts.benchmark_replan`, `scripts.check_cascade_copy`, `scripts.check_database`, `scripts.document_reference`, `scripts.seed_replan_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_cascade`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_job_recovery`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_repair_balance`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: .
- Functions: `v0_id:351`.

## `autoshift5/overtime.py`

Confirmed manual minutes and policy capture; no schedule mutation on entry edits.

- Imports: `autoshift5`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.domain.now`, `autoshift5.input_data`, `autoshift5.input_data.attach_overtime`, `autoshift5.input_data.captured_overtime_entries`, `autoshift5.input_data.current_overtime_policy`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.require`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.version_frames`, `autoshift5.schemas`, `autoshift5.schemas.Revision`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.overtime`, `core.data.overtime.ConvertedBalance`, `core.data.overtime.DEFAULT_POLICY`, `core.data.overtime.policy`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `pydantic`, `pydantic.Field`, `sqlalchemy`, `sqlalchemy.select`, `typing`, `typing.Literal`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.annual`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.overtime_api`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.reporting`, `autoshift5.services`, `autoshift5.year_service`, `tests.test_overtime`, `tests.test_read_views`.
- Direct model references: `BusinessSchedule`, `Employee`, `OvertimeEntry`, `OvertimePolicy`, `OvertimeRevision`, `PlanningMonth`.
- Functions: `save_policy:39`, `history:51`, `save_entry:55`, `transition:72`, `breakdown:84`, `annual_report:102`.

## `autoshift5/overtime_api.py`

Local overtime management, derived totals and Excel export.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.revision`, `autoshift5.downloads`, `autoshift5.downloads.directory`, `autoshift5.downloads.response`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.repository`, `autoshift5.repository.require`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `datetime`, `datetime.date`, `datetime.timedelta`, `openpyxl`, `openpyxl.Workbook`, `sqlalchemy`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.api`.
- Direct model references: `Employee`, `OvertimeEntry`, `OvertimeRevision`.
- Routes: [['GET', '/api/overtime/policy'], ['PUT', '/api/overtime/policy'], ['GET', '/api/overtime'], ['POST', '/api/overtime'], ['PUT', '/api/overtime/{entry_id}'], ['POST', '/api/overtime/{entry_id}/status'], ['GET', '/api/overtime/{entry_id}/history'], ['GET', '/api/work-credit/{year}'], ['GET', '/api/overtime-export']].
- Functions: `register:12`, `policy:14`, `save_policy:18`, `entries:21`, `create:35`, `edit:38`, `transition:41`, `history:44`, `report:50`, `export:54`.

## `autoshift5/overtime_balance.py`

YEAR BALANCE adapter: V1 ledger constants, V0 variables, V2 hard frontier only.  Uses the existing annual CP expressions and CASCADE's solver loop. No new engine.

- Imports: `autoshift5.cascade`, `autoshift5.cascade.CascadeResult`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade.solve_cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_model.previous_with`, `autoshift5.validation`, `autoshift5.validation.repair_metrics`, `autoshift5.validation.validate_month`, `autoshift5.year_balance_cp`, `autoshift5.year_balance_cp.add_terms`, `autoshift5.year_metrics`, `autoshift5.year_metrics.YearMetrics`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `dataclasses`, `dataclasses.replace`, `fractions`, `fractions.Fraction`, `time`, `time.perf_counter`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `autoshift5.year_balance`.
- Direct model references: .
- Functions: `balance_converted_year:24`, `__init__:18`, `terms:20`, `score:21`.

## `autoshift5/provenance.py`

Source/runtime evidence cached only while its file-stat signature is unchanged.

- Imports: `autoshift5.domain`, `autoshift5.domain.digest`, `functools`, `functools.lru_cache`, `hashlib`, `hashlib.sha256`, `importlib.metadata`, `importlib.metadata.version`, `pathlib`, `pathlib.Path`, `sys`.
- Callers: `autoshift5.input_dependencies`, `autoshift5.repository`, `tests.test_refactor_architecture`.
- Direct model references: .
- Functions: `_runtime:11`, `runtime_versions:18`, `_source_hashes:22`, `application_sources:26`.

## `autoshift5/publications.py`

Provisional V1 releases are immutable references, never final approvals.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.check_grid`, `autoshift5.business.frame`, `autoshift5.business.lifecycle`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_versions_current`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.require`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `sqlalchemy`, `sqlalchemy.select`, `sqlalchemy.update`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.business_api`, `tests.test_v1_publications`, `tests.test_v1_reopening`.
- Direct model references: `ScheduleVersion`, `SolverRun`, `State`, `V1Publication`.
- Functions: `latest:10`, `selected_version:14`, `publish:23`.

## `autoshift5/quality_model.py`

Reuse the existing Stage 3 / E01-E06 expressions, one scalar at a time.

- Imports: `core.engine.engine_config`, `core.engine.engine_config.STAGES`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.add_day_balance_v2`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.add_flexible_rotation`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.preference_constraints`, `core.objectives.preference_constraints.add_preferences`, `core.objectives.rest_constraints`, `core.objectives.rest_constraints.add_rest_balance`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`.
- Callers: `autoshift5.annual_fairness`, `autoshift5.repair`.
- Direct model references: .
- Functions: `quality_terms:12`.

## `autoshift5/reopening.py`

Reopen from official V1, with an archived V2 and compare-and-swap protection.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.lifecycle`, `autoshift5.business.operational_codes`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.now`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.repository.validation_for`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.current_recovery`, `autoshift5.schedule_sources.operational_codes`, `autoshift5.schedule_sources.read_lifecycle`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `sqlalchemy`, `sqlalchemy.select`, `sqlalchemy.update`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.business_api`, `tests.test_v1_reopening`.
- Direct model references: `InputSnapshot`, `ScheduleVersion`, `SolverRun`, `State`, `V1Reopen`.
- Functions: `preview:11`, `reopen:25`.

## `autoshift5/repair.py`

Full-code, lexicographic adaptive CP-SAT repair, independent of FRESH/RESUME.

- Imports: `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.assert_grid`, `autoshift5.domain.numeric`, `autoshift5.quality_model`, `autoshift5.quality_model.quality_terms`, `autoshift5.validation`, `autoshift5.validation.cell_weight`, `autoshift5.validation.frozen_cell`, `autoshift5.validation.repair_metrics`, `autoshift5.validation.shift_start`, `autoshift5.validation.short_events`, `autoshift5.validation.validate_repair`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.field`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.timedelta`, `math`, `math.isfinite`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `time`, `time.perf_counter`.
- Callers: `autoshift5.cascade_model`, `autoshift5.cascade_worker`, `autoshift5.replan`, `autoshift5.replan_objectives`, `autoshift5.replan_worker`, `autoshift5.worker`, `autoshift5.year_balance_cp`, `tests.test_cascade`, `tests.test_effective_inputs`, `tests.test_overtime`, `tests.test_repair_balance`, `tests.test_repair_reference`, `tests.test_v50`, `tests.test_year_balance`.
- Direct model references: `add`, `add_abs_equality`, `add_max_equality`, `clear_objective`, `new_bool_var`, `new_int_var`.
- Functions: `full_code_variables:51`, `indicator_difference:66`, `build_repair:73`, `comparison_key:150`, `fixed_request_conflicts:158`, `repair_schedule:169`, `__post_init__:29`, `positive:95`.

## `autoshift5/repair_balance.py`

Bounded fairness refinement; the validated stable repair remains the fallback.

- Imports: `autoshift5.cascade`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade_model`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.Unsupported`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.month_record`, `autoshift5.year_metrics`, `autoshift5.year_metrics.normalized`, `autoshift5.year_metrics.weighted_deviation`, `collections`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.overtime`, `core.data.overtime.cell_minutes`, `core.data.overtime.duty_weights`, `core.data.overtime.enabled`, `core.data.overtime.normalized`, `core.data.overtime.policy`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `core.validation.credit_checks.request_map`, `fractions`, `fractions.Fraction`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `threading`, `threading.Event`, `threading.Thread`, `time`, `time.perf_counter`.
- Callers: `autoshift5.cascade_worker`, `autoshift5.worker`, `tests.test_repair_balance`.
- Direct model references: .
- Functions: `refine_repair:125`, `balanced_proof:132`, `_refine:145`, `__init__:20`, `counts:65`, `score:79`, `report:82`, `terms:86`, `key:215`, `watch:238`.

## `autoshift5/repair_balance_context.py`

Compact immutable workload ledger captured with a repair's input revision.

- Imports: `autoshift5`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.domain`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.attach`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.schedule_sources.ledger_versions`, `collections`, `collections.Counter`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.overtime`, `core.data.overtime.cell_minutes`, `core.data.overtime.enabled`, `core.data.overtime.policy`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.timedelta`, `fractions`, `fractions.Fraction`, `sqlalchemy`, `sqlalchemy.select`.
- Callers: `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.repair_balance`, `autoshift5.services`, `autoshift5.worker`, `tests.test_effective_inputs`, `tests.test_repair_balance`.
- Direct model references: `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `ScheduleVersion`.
- Functions: `month_record:13`, `capture_context:31`, `compact:51`, `hydrate:57`, `right_frame:71`.

## `autoshift5/replan.py`

Capture trial inputs and atomically accept a new V0 manifest; never touch V1/V2.

- Imports: `autoshift5`, `autoshift5.admin_support`, `autoshift5.admin_support.configured`, `autoshift5.business`, `autoshift5.business.lifecycle`, `autoshift5.cascade`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_model.previous_with`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_length`, `autoshift5.domain.now`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.KEY`, `autoshift5.input_dependencies.assert_job_current`, `autoshift5.input_dependencies.capture`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.attach`, `autoshift5.overtime.current_policy`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.schedule_sources.boundary_history`, `autoshift5.schedule_sources.current_recovery`, `autoshift5.schemas`, `autoshift5.schemas.Revision`, `autoshift5.schemas.StrictModel`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.models`, `core.data.models.Employee`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.timedelta`, `pydantic`, `pydantic.Field`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.select`, `sqlalchemy.update`, `typing`, `typing.Literal`, `uuid`, `uuid.uuid4`, `validator.hard_rules`, `validator.hard_rules.config_result`, `validator.result`, `validator.result.Status`.
- Callers: `autoshift5.annual`, `autoshift5.replan_api`, `autoshift5.replan_worker`, `scripts.benchmark_replan`, `tests.test_admin_support`, `tests.test_overtime`, `tests.test_replan`.
- Direct model references: `AnnualPlan`, `AnnualRevision`, `BusinessSchedule`, `Demand`, `Employee`, `HistoricalAssignment`, `InputSnapshot`, `MonthlySetting`, `Permission`, `PlanningMonth`, `RuleProfile`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`, `State`.
- Functions: `months_for:44`, `manifest:48`, `latest:52`, `record_initial:56`, `prepare:65`, `enqueue:162`, `frames_for:197`, `result_codes:213`, `confirm:221`, `options_for:274`, `inspect:279`.

## `autoshift5/replan_api.py`

REPLAN preview/review, confirmation and immutable annual revision history.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.check_grid`, `autoshift5.cascade_model`, `autoshift5.cascade_model.previous_with`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.changed_cells`, `autoshift5.domain.deserialize`, `autoshift5.downloads`, `autoshift5.downloads.directory`, `autoshift5.downloads.response`, `autoshift5.models`, `autoshift5.replan`, `autoshift5.replan_objectives`, `autoshift5.replan_objectives.objective_for`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.schemas`, `autoshift5.schemas.Revision`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.admin_policy`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `dataclasses`, `dataclasses.asdict`, `datetime`, `datetime.date`, `openpyxl`, `openpyxl.Workbook`, `sqlalchemy`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.api`.
- Direct model references: `AnnualPlan`, `AnnualRevision`, `InputSnapshot`, `ScheduleVersion`, `SolverRun`.
- Routes: [['POST', '/api/annual-plans/{plan_id}/replan-preview'], ['POST', '/api/annual-plans/{plan_id}/replan'], ['GET', '/api/annual-plans/{plan_id}/replan/{job_id}'], ['POST', '/api/annual-plans/{plan_id}/replan/{job_id}/confirm'], ['POST', '/api/annual-plans/{plan_id}/replan/{job_id}/discard'], ['GET', '/api/annual-plans/{plan_id}/revisions'], ['GET', '/api/annual-plans/{plan_id}/revisions/{number}'], ['GET', '/api/annual-plans/{plan_id}/revisions/{number}/export']].
- Functions: `mandatory_change:19`, `calendar:30`, `register:37`, `preview:39`, `run:42`, `review:47`, `confirm:70`, `discard:73`, `history:83`, `revision_detail:91`, `export:110`, `resolve:93`.

## `autoshift5/replan_objectives.py`

REPLAN adapter for the existing linked REPAIR model and annual exposure ledger.  No solver here: expressions and independently recounted objective values share only definitions of exposure. CP execution/cancellation stays in CASCADE.

- Imports: `autoshift5`, `autoshift5.cascade_model`, `autoshift5.cascade_model.previous_with`, `autoshift5.domain`, `autoshift5.domain.CODE_ID`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.indicator_difference`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.require`, `autoshift5.year_metrics`, `autoshift5.year_metrics.SHIFT`, `autoshift5.year_metrics.YearMetrics`, `autoshift5.year_metrics.normalized`, `autoshift5.year_metrics.weighted_deviation`, `collections`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.overtime`, `core.data.overtime.ConvertedBalance`, `core.engine.checkpoint`, `core.engine.checkpoint.LENGTHS`, `core.engine.engine_config`, `core.engine.engine_config.STAGES`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `datetime`, `datetime.date`, `fractions`, `fractions.Fraction`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`.
- Callers: `autoshift5.replan_api`, `autoshift5.replan_worker`, `tests.test_overtime`.
- Direct model references: `InputSnapshot`.
- Functions: `objective_for:160`, `__init__:26`, `active:54`, `counts:58`, `score:78`, `terms:93`, `report:140`.

## `autoshift5/replan_worker.py`

Durable REPLAN job using the existing warm-started CASCADE solver.

- Imports: `autoshift5`, `autoshift5.cascade`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade.solve_cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_model.previous_with`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.now`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_job_current`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair.repair_schedule`, `autoshift5.replan`, `autoshift5.replan.frames_for`, `autoshift5.replan.inspect`, `autoshift5.replan.manifest`, `autoshift5.replan.options_for`, `autoshift5.replan_objectives`, `autoshift5.replan_objectives.ReplanObjective`, `autoshift5.replan_objectives.objective_for`, `autoshift5.repository`, `autoshift5.repository.require`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.year_balance`, `autoshift5.year_balance.balance_year`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `sqlalchemy`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.update`, `time`, `time.perf_counter`.
- Callers: `autoshift5.worker`, `scripts.benchmark_replan`, `tests.test_overtime`, `tests.test_replan`.
- Direct model references: `SolverRun`, `State`.
- Functions: `execute_replan:20`, `cancelled:28`, `emit:32`.

## `autoshift5/reporting.py`

Preserve the existing six-sheet exporter and add version/repair metadata.

- Imports: `autoshift5`, `autoshift5.annual`, `autoshift5.annual.annual_statistics`, `autoshift5.domain`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.breakdown`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.repository.validation_for`, `core.data.overtime`, `core.data.overtime.enabled`, `core.data.overtime.policy`, `core.reporting.excel_report`, `core.reporting.excel_report.body`, `core.reporting.excel_report.header`, `core.reporting.excel_report.widths`, `core.reporting.excel_report.write_full_report`, `datetime`, `datetime.datetime`, `io`, `io.BytesIO`, `openpyxl`, `openpyxl.Workbook`, `openpyxl.load_workbook`, `openpyxl.styles`, `openpyxl.styles.Border`, `openpyxl.styles.Side`, `openpyxl.utils`, `openpyxl.utils.get_column_letter`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.select`, `tempfile`, `tempfile.TemporaryDirectory`, `uuid`, `uuid.uuid4`, `validator.quality`, `validator.quality.validate_quality`.
- Callers: `autoshift5.api`, `scripts.benchmark_annual`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_v50`, `tests.test_year_balance`.
- Direct model references: `InputSnapshot`, `ScheduleChange`, `ScheduleVersion`.
- Functions: `export_version:18`, `export_annual:79`.

## `autoshift5/repository.py`

Persist immutable input snapshots; read helpers remain import-compatible.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.digest`, `autoshift5.domain.serialize`, `autoshift5.input_data`, `autoshift5.input_data.align_reference`, `autoshift5.input_data.load_month`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.KEY`, `autoshift5.input_dependencies.for_snapshot`, `autoshift5.models`, `autoshift5.provenance`, `autoshift5.provenance.application_sources`, `autoshift5.provenance.runtime_versions`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.codes_for`, `autoshift5.schedule_sources.require`, `sqlalchemy`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.admin_support`, `autoshift5.annual`, `autoshift5.api`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.importer`, `autoshift5.jobs`, `autoshift5.overtime`, `autoshift5.overtime_api`, `autoshift5.publications`, `autoshift5.reopening`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_worker`, `autoshift5.reporting`, `autoshift5.services`, `autoshift5.validation_policy`, `autoshift5.worker`, `autoshift5.year_clear`, `autoshift5.year_service`, `scripts.benchmark_business`, `scripts.seed_admin_support_e2e`, `scripts.seed_business_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_cascade`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: `InputSnapshot`, `PlanningMonth`, `RuleProfile`, `ValidationResult`.
- Functions: `snapshot:12`, `validation_for:29`.

## `autoshift5/schedule_sources.py`

Authoritative read-only schedule selection. No application-service imports.

- Imports: `autoshift5`, `autoshift5.models`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `datetime`, `datetime.date`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.and_`, `sqlalchemy.or_`, `sqlalchemy.orm`, `sqlalchemy.orm.Session`, `sqlalchemy.select`.
- Callers: `autoshift5.admin_support`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.input_data`, `autoshift5.input_dependencies`, `autoshift5.overtime`, `autoshift5.reopening`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_objectives`, `autoshift5.repository`, `autoshift5.services`, `autoshift5.version_service`, `autoshift5.year_service`, `scripts.check_database`, `tests.test_v1_reopening`.
- Direct model references: `Assignment`, `BusinessSchedule`, `InputSnapshot`, `OperationalAssignment`, `PlanningMonth`, `ScheduleVersion`, `V1Reopen`.
- Functions: `read_lifecycle:8`, `require:15`, `codes_for:22`, `version_frames:27`, `hard_history_days:39`, `boundary_history:45`, `operational_codes:56`, `boundary_codes:60`, `repair_reference:73`, `ledger_versions:87`, `metric_context:98`, `current_recovery:122`.

## `autoshift5/schemas.py`

Typed external contracts; business constraints live in application services.

- Imports: `datetime`, `datetime.date`, `datetime.datetime`, `pydantic`, `pydantic.AwareDatetime`, `pydantic.BaseModel`, `pydantic.ConfigDict`, `pydantic.Field`, `pydantic.model_validator`, `typing`, `typing.Literal`.
- Callers: `autoshift5.admin_support`, `autoshift5.api`, `autoshift5.business_api`, `autoshift5.overtime`, `autoshift5.replan`, `autoshift5.replan_api`, `scripts.benchmark_annual`, `scripts.benchmark_business`, `scripts.check_cascade_copy`, `tests.test_admin_support`, `tests.test_cascade`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_job_recovery`, `tests.test_overtime`, `tests.test_repair_balance`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: .
- Functions: `valid_range:45`.

## `autoshift5/serialization.py`

API serialization, including local-time presentation and legacy job labels.

- Imports: `autoshift5.domain`, `autoshift5.domain.LOCAL_TZ`, `datetime`, `datetime.datetime`, `datetime.timezone`.
- Callers: `autoshift5.admin_support`, `autoshift5.annual`, `autoshift5.api`, `autoshift5.business_api`, `autoshift5.cascade_service`, `autoshift5.overtime`, `autoshift5.overtime_api`, `autoshift5.publications`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.services`, `autoshift5.year_service`.
- Direct model references: .
- Functions: `row_dict:6`, `job_dict:14`.

## `autoshift5/services.py`

Application use cases. Transactions are short; optimization happens elsewhere.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.approved_guard`, `autoshift5.business.lifecycle`, `autoshift5.business.repair_reference`, `autoshift5.cascade_service`, `autoshift5.cascade_service.enqueue_cascade`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.BoundaryConflict`, `autoshift5.domain.CODES`, `autoshift5.domain.Conflict`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.Unsupported`, `autoshift5.domain.changed_cells`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_gaps`, `autoshift5.domain.now`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.KEY`, `autoshift5.input_dependencies.assert_versions_current`, `autoshift5.input_dependencies.capture`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.current_policy`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.capture_context`, `autoshift5.repository`, `autoshift5.repository.application_sources`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.repository.validation_for`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.boundary_codes`, `autoshift5.serialization`, `autoshift5.serialization.job_dict`, `autoshift5.serialization.row_dict`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.frozen_cell`, `autoshift5.validation.shift_start`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.year_service`, `autoshift5.year_service.enqueue_balance`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.calendar_states`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.asdict`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.timedelta`, `datetime.timezone`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`, `validator.catalog`, `validator.catalog.RULES`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `autoshift5.api`, `autoshift5.bootstrap`, `autoshift5.validation_policy`, `autoshift5.worker`, `scripts.benchmark_annual`, `scripts.benchmark_business`, `scripts.benchmark_replan`, `scripts.check_cascade_copy`, `scripts.seed_admin_support_e2e`, `scripts.seed_business_e2e`, `scripts.seed_replan_e2e`, `tests.test_refactor_database`, `tests.test_v50`.
- Direct model references: `AnnualPlan`, `Demand`, `Employee`, `Holiday`, `InputSnapshot`, `MonthlySetting`, `Permission`, `PlanningMonth`, `Preference`, `Request`, `RequestRevision`, `RuleProfile`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`.
- Functions: `__init__:23`, `state:27`, `months:31`, `calendar:35`, `calendar_in_session:39`, `requests:64`, `request_batch:68`, `request_transition:105`, `set_preference:122`, `employee:138`, `rules:185`, `calendar_config:207`, `lock:230`, `compare:246`, `confirm:255`, `_check_neighbors:300`, `edit_draft:321`, `enqueue:353`, `jobs:451`, `job:455`.

## `autoshift5/validation.py`

Independent full-code repair and boundary validation. No Solver imports.

- Imports: `autoshift5.domain`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.assert_grid`, `autoshift5.domain.changed_cells`, `autoshift5.domain.history_gaps`, `autoshift5.domain.history_length`, `collections`, `collections.Counter`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.datetime`, `datetime.time`, `datetime.timedelta`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`.
- Callers: `autoshift5.annual`, `autoshift5.annual_fairness`, `autoshift5.api`, `autoshift5.business`, `autoshift5.cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_service`, `autoshift5.input_data`, `autoshift5.overtime_balance`, `autoshift5.repair`, `autoshift5.replan`, `autoshift5.replan_worker`, `autoshift5.services`, `autoshift5.validation_policy`, `autoshift5.worker`, `autoshift5.year_balance`, `autoshift5.year_clear`, `scripts.benchmark_business`, `scripts.seed_admin_support_e2e`, `scripts.seed_business_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: .
- Functions: `shift_start:15`, `frozen_cell:23`, `short_events:27`, `cell_weight:42`, `repair_metrics:46`, `validate_repair:75`, `validate_month:99`, `boundary_report:107`.

## `autoshift5/validation_policy.py`

Explicit, audited switch for nonshift-hour checks, preserving immutable snapshots.

- Imports: `argparse`, `autoshift5`, `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.ROOT`, `autoshift5.db.audit`, `autoshift5.db.backup`, `autoshift5.db.bump`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.now`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `json`, `sqlalchemy`, `sqlalchemy.select`, `uuid`, `uuid.uuid4`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `tests.test_work_time_toggle`.
- Direct model references: `BusinessSchedule`, `PlanningMonth`, `Request`, `RuleProfile`, `ScheduleVersion`, `SolverRun`.
- Functions: `set_work_time_enabled:14`.

## `autoshift5/version_service.py`

Create an immutable version and advance its draft lifecycle in one transaction.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.draft_saved`, `autoshift5.domain`, `autoshift5.domain.assert_grid`, `autoshift5.domain.changed_cells`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.codes_for`, `autoshift5.schedule_sources.require`, `datetime`, `datetime.date`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.cascade_worker`, `autoshift5.importer`, `autoshift5.reopening`, `autoshift5.replan`, `autoshift5.services`, `autoshift5.validation_policy`, `autoshift5.worker`, `scripts.benchmark_business`, `scripts.seed_admin_support_e2e`, `scripts.seed_business_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: `Assignment`, `ObjectiveScore`, `PlanningMonth`, `ScheduleChange`, `ScheduleVersion`, `ValidationResult`.
- Functions: `save_version:10`.

## `autoshift5/worker.py`

One owned process per durable job. No database transaction spans a solve.

- Imports: `autoshift5`, `autoshift5.annual_fairness`, `autoshift5.annual_fairness.counts_for`, `autoshift5.annual_fairness.eligibility_record`, `autoshift5.annual_fairness.refine_annual`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_worker`, `autoshift5.cascade_worker.execute_cascade`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.audit`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.BoundaryConflict`, `autoshift5.domain.Cancelled`, `autoshift5.domain.Conflict`, `autoshift5.domain.NoSolution`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_gaps`, `autoshift5.domain.history_length`, `autoshift5.domain.now`, `autoshift5.domain.numeric`, `autoshift5.domain.serialize`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_job_current`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair.repair_schedule`, `autoshift5.repair_balance`, `autoshift5.repair_balance.balanced_proof`, `autoshift5.repair_balance.refine_repair`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.hydrate`, `autoshift5.repair_balance_context.right_frame`, `autoshift5.replan_worker`, `autoshift5.replan_worker.execute_replan`, `autoshift5.repository`, `autoshift5.repository.align_reference`, `autoshift5.repository.application_sources`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.year_balance`, `autoshift5.year_balance.balance_year`, `autoshift5.year_metrics`, `autoshift5.year_metrics.YearMetrics`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.overtime`, `core.data.overtime.enabled`, `core.engine.autoshift_engine`, `core.engine.autoshift_engine.run_schedule`, `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.active_vector`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.write_checkpoint`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `core.engine.engine_config.STAGES`, `core.engine.objective_engine`, `core.engine.objective_engine.active_layers`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.timedelta`, `json`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.select`, `sqlalchemy.update`, `sys`, `time`, `time.perf_counter`, `traceback`, `uuid`, `uuid.uuid4`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `scripts.benchmark_annual`, `scripts.benchmark_business`, `scripts.benchmark_replan`, `scripts.check_cascade_copy`, `tests.test_admin_support`, `tests.test_cascade`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_overtime`, `tests.test_repair_balance`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_v50`, `tests.test_year_balance`, `tests.test_year_clear`.
- Direct model references: `InputSnapshot`, `PlanningMonth`, `Request`, `ScheduleVersion`, `SolverRun`, `State`.
- Functions: `execute:30`, `is_cancelled:65`, `emit:70`, `check_boundary:119`, `check_generated:229`.

## `autoshift5/year_balance.py`

Warm-started annual rebalancing with cheap exchanges and bounded CP windows.

- Imports: `autoshift5.cascade`, `autoshift5.cascade.CascadeResult`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade_model`, `autoshift5.cascade_model.physical_previous`, `autoshift5.cascade_model.previous_with`, `autoshift5.domain`, `autoshift5.domain.numeric`, `autoshift5.overtime_balance`, `autoshift5.overtime_balance.balance_converted_year`, `autoshift5.validation`, `autoshift5.validation.frozen_cell`, `autoshift5.validation.shift_start`, `autoshift5.validation.validate_month`, `autoshift5.year_balance_cp`, `autoshift5.year_balance_cp.refine_windows`, `autoshift5.year_metrics`, `autoshift5.year_metrics.ONE`, `autoshift5.year_metrics.SHIFT`, `autoshift5.year_metrics.YearMetrics`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.overtime`, `core.data.overtime.cell_minutes`, `core.data.overtime.enabled`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.credit_checks.target_credit`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.timedelta`, `random`, `random.Random`, `time`, `time.perf_counter`.
- Callers: `autoshift5.cascade_worker`, `autoshift5.replan_worker`, `autoshift5.worker`, `tests.test_overtime`, `tests.test_year_balance`.
- Direct model references: .
- Functions: `balance_year:122`, `__init__:20`, `exchange:38`, `evaluate:56`, `valid:86`, `try_exchange:110`, `at_equal_target:143`.

## `autoshift5/year_balance_cp.py`

Small linked CP windows refine the independently scored whole-year ledger.

- Imports: `autoshift5.cascade`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade_model`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_model.previous_with`, `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.CODE_ID`, `autoshift5.repair`, `autoshift5.repair.indicator_difference`, `autoshift5.year_metrics`, `autoshift5.year_metrics.SHIFT`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.validation.credit_checks`, `core.validation.credit_checks.target_credit`, `dataclasses`, `dataclasses.replace`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `threading`, `threading.Event`, `threading.Thread`, `time`, `time.perf_counter`.
- Callers: `autoshift5.overtime_balance`, `autoshift5.year_balance`, `tests.test_effective_inputs`, `tests.test_year_balance`.
- Direct model references: .
- Functions: `add_terms:16`, `refine_windows:75`, `eq:33`, `deviation:43`, `watch:108`.

## `autoshift5/year_clear.py`

Reset a future draft year without deleting immutable schedule history.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.audit`, `autoshift5.db.backup`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.now`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.validation`, `autoshift5.validation.shift_start`, `collections`, `collections.Counter`, `datetime`, `datetime.date`, `datetime.timedelta`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.func`, `sqlalchemy.or_`, `sqlalchemy.select`, `sqlalchemy.update`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.api`, `tests.test_year_clear`.
- Direct model references: `AnnualPlan`, `AuditLog`, `BusinessSchedule`, `HistoricalAssignment`, `PlanningMonth`, `Request`, `RequestRevision`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`, `State`.
- Functions: `cleared_history:14`, `inspect_clear:20`, `preview_clear:65`, `clear_year:69`.

## `autoshift5/year_metrics.py`

Independent annual counts and exposure-adjusted fairness. No Solver imports.

- Imports: `collections`, `collections.Counter`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.overtime`, `core.data.overtime.ConvertedBalance`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `datetime`, `datetime.timedelta`, `fractions`, `fractions.Fraction`, `functools`, `functools.reduce`, `math`, `math.gcd`.
- Callers: `autoshift5.annual`, `autoshift5.business`, `autoshift5.overtime_balance`, `autoshift5.repair_balance`, `autoshift5.replan_objectives`, `autoshift5.worker`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `tests.test_effective_inputs`, `tests.test_overtime`, `tests.test_year_balance`.
- Direct model references: .
- Functions: `weighted_deviation:17`, `normalized:23`, `weekend_records:28`, `__init__:43`, `is_shift:88`, `full:92`, `counts:97`, `score:120`, `report:137`, `cell:94`.

## `autoshift5/year_service.py`

Capture an existing year's immutable inputs for draft-only rebalancing.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.audit`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.domain.now`, `autoshift5.input_data`, `autoshift5.input_data.load_month`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.KEY`, `autoshift5.input_dependencies.capture`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.attach`, `autoshift5.overtime.current_policy`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.current_recovery`, `autoshift5.schedule_sources.operational_codes`, `autoshift5.serialization`, `autoshift5.serialization.row_dict`, `datetime`, `datetime.date`, `datetime.timedelta`, `sqlalchemy`, `sqlalchemy.select`, `sqlalchemy.update`, `uuid`, `uuid.uuid4`.
- Callers: `autoshift5.services`.
- Direct model references: `AnnualPlan`, `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `Request`, `RuleProfile`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`, `State`.
- Functions: `enqueue_balance:11`.

## `core/__init__.py`

AutoShift application packages.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/constraints/__init__.py`

AutoShift constraints package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/constraints/admin_constraints.py`

Giai đoạn 3: rule ADMIN, công và hàm mục tiêu phân cấp cho cả 21 người.

- Imports: `core.constraints.credit_constraints`, `core.constraints.credit_constraints.add_demand_constraints`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.validate_admin_requests`, `core.validation.credit_checks`, `core.validation.credit_checks.SHIFT_CODES`, `core.validation.credit_checks.check_work_credit`, `core.validation.credit_checks.target_credit`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `autoshift5.cascade_model`, `core.model.engine_model`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_quality`.
- Direct model references: `add`, `add_abs_equality`, `add_max_equality`, `add_min_equality`, `minimize`, `new_bool_var`, `new_int_var`.
- Functions: `add_admin_constraints:23`, `add_all_request_constraints:38`, `add_workforce_objective:48`.

## `core/constraints/credit_constraints.py`

Bước 2.6: thêm rule nhu cầu, đăng ký và biến công; không sửa nhóm A/B.

- Imports: `core.validation.credit_checks`, `core.validation.credit_checks.NON_SHIFT_CODES`, `core.validation.credit_checks.SHIFT_CODES`, `core.validation.credit_checks.check_work_credit`, `core.validation.credit_checks.demand_requirements`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `autoshift5.cascade_model`, `core.constraints.admin_constraints`, `core.model.engine_model`, `tests.reference_stage3`, `tests.test_credits`.
- Direct model references: `add`, `add_abs_equality`, `add_max_equality`, `add_min_equality`, `minimize`, `new_int_var`.
- Functions: `add_demand_constraints:17`, `add_request_constraints:24`, `add_credit_objective:37`.

## `core/constraints/hard_constraints.py`

Các ràng buộc bắt buộc, bước 2.2 (A02, A03, A04, A06).

- Imports: `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.models`, `core.data.models.MonthData`, `core.model.model_builder`, `core.model.model_builder.ScheduleModel`, `core.validation.sequence_checks`, `core.validation.sequence_checks.SHIFT_CODES`, `core.validation.sequence_checks.history_codes`, `core.validation.sequence_checks.sequence_limits`, `core.validation.transition_checks`, `core.validation.transition_checks.forbidden_pairs`, `core.validation.transition_checks.transition_config`, `datetime`, `datetime.timedelta`.
- Callers: `autoshift5.cascade_model`, `core.model.engine_model`, `tests.reference_stage3`, `tests.test_continuity`, `tests.test_credits`, `tests.test_effective_inputs`, `tests.test_sequences`, `tests.test_staffing`, `tests.test_transitions`.
- Direct model references: .
- Functions: `_int:7`, `add_staffing_constraints:13`, `add_shift_eligibility:37`, `disable_admin_for_trial:54`, `add_previous_day_continuity:62`, `add_consecutive_shift_constraints:108`, `add_shift_transition_constraints:129`.

## `core/data/__init__.py`

AutoShift data package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/data/calendar_utils.py`

See public functions and callers below.

- Imports: `calendar`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `datetime`, `datetime.date`, `datetime.timedelta`.
- Callers: `autoshift5.admin_support`, `autoshift5.annual`, `autoshift5.annual_fairness`, `autoshift5.business`, `autoshift5.cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_service`, `autoshift5.domain`, `autoshift5.importer`, `autoshift5.input_data`, `autoshift5.input_dependencies`, `autoshift5.overtime`, `autoshift5.overtime_balance`, `autoshift5.repair`, `autoshift5.repair_balance`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_objectives`, `autoshift5.replan_worker`, `autoshift5.schedule_sources`, `autoshift5.services`, `autoshift5.validation`, `autoshift5.validation_policy`, `autoshift5.worker`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `autoshift5.year_metrics`, `core.data.data_loader`, `core.data.effective_staff`, `core.data.overtime`, `core.engine.autoshift_engine`, `core.model.model_builder`, `core.objectives.preference_checks`, `core.reporting.excel_report`, `core.validation.admin_checks`, `core.validation.credit_checks`, `scripts.check_database`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_clean_release`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`, `tests.test_flexible49`, `tests.test_input`, `tests.test_preferences`, `tests.test_rest_balance`, `tests.test_v50`, `tests.test_year_balance`, `validator.excel_schedule`, `validator.hard_rules`, `validator.quality`, `validator.structure`, `validator.working_time`.
- Direct model references: .
- Functions: `month_days:6`, `previous_days:10`, `standard_credit:15`, `employee_credit:19`.

## `core/data/data_loader.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.employee_credit`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.previous_days`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.data.work_codes`, `core.data.work_codes.CODES`, `datetime`, `datetime.date`, `datetime.datetime`, `json`, `openpyxl`, `openpyxl.load_workbook`, `pathlib`, `pathlib.Path`.
- Callers: `autoshift5.importer`, `core.objectives.preference_checks`, `run_autoshift`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_checkpoint`, `tests.test_clean_release`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`, `tests.test_flexible49`, `tests.test_input`, `tests.test_model_builder`, `tests.test_night_balance`, `tests.test_quality`, `tests.test_v50`, `tests.test_validator51`, `tests.test_validator52`, `tests.test_validator53`, `tests.test_validator54`, `tests.test_validator55`, `tests.test_validator56`, `validator.__main__`.
- Direct model references: .
- Functions: `as_date:12`, `as_int:18`, `flag:25`, `code:31`, `rows:35`, `load_data:46`, `basic_warnings:102`.

## `core/data/effective_staff.py`

Date-effective roles recorded inside the existing immutable rules snapshot.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.models`, `core.data.models.Employee`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.replace`.
- Callers: `autoshift5.admin_support`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.input_data`, `autoshift5.repair`, `autoshift5.repair_balance`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_objectives`, `autoshift5.services`, `autoshift5.validation`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `autoshift5.year_metrics`, `core.constraints.admin_constraints`, `core.constraints.hard_constraints`, `core.data.overtime`, `core.reporting.excel_report`, `core.validation.admin_checks`, `core.validation.credit_checks`, `tests.test_admin_support`, `tests.test_effective_inputs`, `validator.hard_rules`, `validator.quality`.
- Direct model references: .
- Functions: `employee_on:12`, `shift_days:27`, `calendar_states:31`, `admin_support_allowed:48`.

## `core/data/models.py`

See public functions and callers below.

- Imports: `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.date`.
- Callers: `autoshift5.domain`, `autoshift5.input_data`, `autoshift5.replan`, `core.constraints.hard_constraints`, `core.data.calendar_utils`, `core.data.data_loader`, `core.data.effective_staff`, `core.model.model_builder`, `scripts.benchmark_refactor`, `tests.test_adaptive`, `tests.test_admin`, `tests.test_admin_support`, `tests.test_cascade`, `tests.test_checkpoint`, `tests.test_clean_release`, `tests.test_continuity`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`, `tests.test_lns`, `tests.test_night_balance`, `tests.test_preferences`, `tests.test_quality`, `tests.test_repair_balance`, `tests.test_repair_reference`, `tests.test_rest_balance`, `tests.test_rotation`, `tests.test_sequences`, `tests.test_staffing`, `tests.test_transitions`, `tests.test_v50`, `tests.test_work_time_toggle`, `tests.test_year_balance`.
- Direct model references: .
- Functions: .

## `core/data/overtime.py`

Exact integer-minute credit definitions shared by solvers and reports.

- Imports: `collections`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `datetime`, `datetime.date`, `fractions`, `fractions.Fraction`, `functools`, `functools.reduce`, `math`, `math.gcd`, `math.lcm`.
- Callers: `autoshift5.cascade_service`, `autoshift5.cascade_worker`, `autoshift5.input_data`, `autoshift5.overtime`, `autoshift5.repair_balance`, `autoshift5.repair_balance_context`, `autoshift5.replan_objectives`, `autoshift5.reporting`, `autoshift5.worker`, `autoshift5.year_balance`, `autoshift5.year_metrics`, `tests.test_overtime`.
- Direct model references: .
- Functions: `policy:15`, `enabled:19`, `entries:22`, `cell_minutes:25`, `normalized:30`, `duty_weights:36`, `__init__:45`, `counts:62`, `score:73`, `expressions:78`, `terms:93`, `adjusted_weights:102`.

## `core/data/work_codes.py`

Agreed base credits. Order is the persisted full-code solver encoding.

- Imports: `types`, `types.MappingProxyType`.
- Callers: `autoshift5.db`, `autoshift5.domain`, `core.data.data_loader`, `core.validation.credit_checks`.
- Direct model references: .
- Functions: .

## `core/engine/__init__.py`

AutoShift engine package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/engine/autoshift_engine.py`

Public application service for CLI, future UI and later repair workflow.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.standard_credit`, `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.read_checkpoint`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.choose_checkpoint`, `core.engine.engine_checkpoint.migrate_checkpoint`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `core.engine.objective_engine`, `core.engine.objective_engine.ObjectiveResult`, `core.engine.objective_engine.active_layers`, `core.engine.objective_engine.make_checkpoint`, `core.engine.objective_engine.solve_objectives`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.preference_checks`, `core.objectives.preference_checks.validate_preferences`, `core.reporting.schedule_report`, `core.reporting.schedule_report.ScheduleReport`, `core.reporting.schedule_report.collect_report`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.replace`, `pathlib`, `pathlib.Path`, `validator.engine_gate`, `validator.engine_gate.GateResult`, `validator.engine_gate.check_candidate`, `validator.engine_gate.validate_and_persist`, `validator.structure`, `validator.structure.checkpoint_cells`.
- Callers: `autoshift5.worker`, `run_autoshift`, `scripts.benchmark_replan`, `tests.test_engine`, `tests.test_validator56`.
- Direct model references: .
- Functions: `run_schedule:39`, `assignments:30`, `codes:32`, `status:34`.

## `core/engine/checkpoint.py`

Persistent incumbent. Pure Python; no solver dependency.

- Imports: `dataclasses`, `dataclasses.asdict`, `dataclasses.dataclass`, `datetime`, `datetime.date`, `hashlib`, `json`, `os`, `pathlib`, `pathlib.Path`, `tempfile`.
- Callers: `autoshift5.replan_objectives`, `autoshift5.worker`, `core.engine.autoshift_engine`, `core.engine.engine_checkpoint`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.adaptive_policy`, `core.optimization.lns_neighborhood`, `run_autoshift`, `scripts.benchmark_refactor`, `tests.test_adaptive`, `tests.test_checkpoint`, `tests.test_clean_release`, `tests.test_engine`, `tests.test_flexible49`, `tests.test_lns`, `tests.test_replan`, `tests.test_validator51`, `tests.test_validator52`, `tests.test_validator53`, `tests.test_validator54`, `tests.test_validator55`, `tests.test_validator56`, `validator.__main__`, `validator.engine_gate`.
- Direct model references: .
- Functions: `digest:15`, `source_hashes:19`, `fingerprints:30`, `fingerprints_from_sources:37`, `checkpoint_path:46`, `payload:61`, `read_checkpoint:67`, `write_checkpoint:87`, `reusable_prefix:100`, `prefix_length:109`, `active_vector:118`.

## `core/engine/engine_checkpoint.py`

Checkpoint migration and persistence policy; same schema and real/demo paths.

- Imports: `core.engine.checkpoint`, `core.engine.checkpoint.active_vector`, `core.engine.checkpoint.fingerprints_from_sources`, `core.engine.checkpoint.source_hashes`, `core.optimization.adaptive_policy`, `core.optimization.adaptive_policy.ADAPTIVE_CORE`, `core.optimization.lns_neighborhood`, `core.optimization.lns_neighborhood.NEW_CORE`, `dataclasses`, `dataclasses.replace`, `json`, `pathlib`, `pathlib.Path`.
- Callers: `core.engine.autoshift_engine`, `tests.test_clean_release`, `tests.test_engine`, `tests.test_flexible49`, `tests.test_replan`, `tests.test_validator51`, `tests.test_validator56`.
- Direct model references: .
- Functions: `_manifest:10`, `historical_fingerprints:15`, `model_builder_matches:29`, `migrate_checkpoint:37`, `choose_checkpoint:47`.

## `core/engine/engine_config.py`

Stable public configuration and ordered objective registry for AutoShift.

- Imports: `dataclasses`, `dataclasses.dataclass`, `math`, `math.isfinite`, `secrets`, `secrets.randbits`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `autoshift5.replan_objectives`, `autoshift5.worker`, `core.engine.autoshift_engine`, `core.engine.objective_engine`, `core.reporting.schedule_report`, `run_autoshift`, `scripts.benchmark_replan`, `tests.test_clean_release`, `tests.test_engine`, `tests.test_validator51`, `tests.test_validator56`.
- Direct model references: .
- Functions: `__post_init__:46`, `budget_for:59`, `search_mode:63`.

## `core/engine/objective_engine.py`

Unified objective engine: one ordered pipeline, immutable options, structured result.

- Imports: `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.active_vector`, `core.engine.checkpoint.prefix_length`, `core.engine.checkpoint.reusable_prefix`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `core.engine.engine_config.KEYS`, `core.engine.engine_config.STAGES`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_checks.e01_lower_bound`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.add_day_balance_v2`, `core.objectives.day_balance_v2.day_bound`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.add_flexible_rotation`, `core.objectives.flexible_rotation.flexible_rows`, `core.objectives.flexible_rotation.flexible_score`, `core.objectives.night_checks`, `core.objectives.night_checks.night_lower_bound`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.preference_checks`, `core.objectives.preference_checks.preference_lower`, `core.objectives.preference_checks.preference_rows`, `core.objectives.preference_checks.preference_score`, `core.objectives.preference_checks.validate_preferences`, `core.objectives.preference_constraints`, `core.objectives.preference_constraints.add_preferences`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.rest_bound_v2`, `core.objectives.rest_bound_v2.weekend_lower_v2`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rest_constraints`, `core.objectives.rest_constraints.add_rest_balance`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.rotation_rows`, `core.objectives.rotation_checks.rotation_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective`, `core.optimization.objective.lock_workforce`, `core.optimization.objective_alns`, `core.optimization.objective_alns.refine_alns`, `core.optimization.objective_day_v2`, `core.optimization.objective_day_v2.refine_day`, `core.optimization.objective_days`, `core.optimization.objective_days.refine_bounded`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.objective_lex_v2.scalar`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.score_workforce`, `core.optimization.objective_rest`, `core.optimization.objective_rest.refine_rest`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.replace`.
- Callers: `autoshift5.worker`, `core.engine.autoshift_engine`.
- Direct model references: `add`, `clear_hints`, `clear_objective`, `get_int_var_from_proto_index`.
- Functions: `active_layers:67`, `scorers:71`, `scores_of:84`, `hard_errors:87`, `validate_incumbent:95`, `partial_hint:108`, `choose_on_tie:116`, `solve_objectives:123`, `make_checkpoint:222`, `statuses:48`, `proven_prefix:52`, `proven:56`, `rest:73`, `verify:162`.

## `core/legacy/__init__.py`

AutoShift legacy package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/legacy/objective_preferences.py`

E06 sau E05: dùng nguyên mô hình và các điểm đã khóa của 4.5.

- Imports: `core.legacy.objective_rotation`, `core.legacy.objective_rotation.Quality45`, `core.legacy.objective_rotation.solve_quality45`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.night_checks`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.preference_checks`, `core.objectives.preference_checks.preference_lower`, `core.objectives.preference_checks.preference_rows`, `core.objectives.preference_checks.preference_score`, `core.objectives.preference_checks.validate_preferences`, `core.objectives.preference_constraints`, `core.objectives.preference_constraints.add_preferences`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.rotation_rows`, `core.objectives.rotation_checks.rotation_score`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.score_workforce`, `dataclasses`, `dataclasses.dataclass`, `math`, `math.isfinite`.
- Callers: `core.legacy.objective_resume`.
- Direct model references: .
- Functions: `solve_quality46:25`, `proven:21`, `rest:31`, `verify:38`, `score:42`.

## `core/legacy/objective_resume.py`

4.7.1/2: one resumable lexicographic chain, reusing 4.6 builders/refiners.

- Imports: `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.active_vector`, `core.engine.checkpoint.prefix_length`, `core.engine.checkpoint.reusable_prefix`, `core.legacy.objective_preferences`, `core.legacy.objective_preferences.Quality46`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_checks.e01_lower_bound`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.add_day_balance_v2`, `core.objectives.day_balance_v2.day_bound`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.night_checks`, `core.objectives.night_checks.night_lower_bound`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.preference_checks`, `core.objectives.preference_checks.preference_lower`, `core.objectives.preference_checks.preference_rows`, `core.objectives.preference_checks.preference_score`, `core.objectives.preference_checks.validate_preferences`, `core.objectives.preference_constraints`, `core.objectives.preference_constraints.add_preferences`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.rest_bound_v2`, `core.objectives.rest_bound_v2.weekend_lower_v2`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rest_constraints`, `core.objectives.rest_constraints.add_rest_balance`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.rotation_rows`, `core.objectives.rotation_checks.rotation_score`, `core.objectives.rotation_constraints`, `core.objectives.rotation_constraints.add_rotation_balance`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective`, `core.optimization.objective.lock_workforce`, `core.optimization.objective_day_v2`, `core.optimization.objective_day_v2.refine_day`, `core.optimization.objective_days`, `core.optimization.objective_days.refine_bounded`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.objective_lex_v2.scalar`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.hint`, `core.optimization.objective_night.score_workforce`, `core.optimization.objective_rest`, `core.optimization.objective_rest.refine_rest`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`.
- Callers: `tests.test_checkpoint`.
- Direct model references: `add`, `clear_hints`, `clear_objective`, `get_int_var_from_proto_index`.
- Functions: `active_layers:33`, `scorers:37`, `scores_of:50`, `hard_errors:53`, `validate_incumbent:61`, `partial_hint:74`, `choose_on_tie:82`, `solve_quality47:89`, `make_checkpoint:183`, `rest:39`, `verify:124`.

## `core/legacy/objective_rotation.py`

Bước 4.5: E04b cận chặt hơn và E05 chuyển ca.

- Imports: `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.night_checks`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.rest_bound_v2`, `core.objectives.rest_bound_v2.weekend_lower_v2`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rest_constraints`, `core.objectives.rest_constraints.add_rest_balance`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.rotation_rows`, `core.objectives.rotation_checks.rotation_score`, `core.objectives.rotation_constraints`, `core.objectives.rotation_constraints.add_rotation_balance`, `core.optimization.objective_days_v2`, `core.optimization.objective_days_v2.Quality431`, `core.optimization.objective_days_v2.solve_quality431`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.score_workforce`, `core.optimization.objective_rest`, `core.optimization.objective_rest.refine_rest`, `dataclasses`, `dataclasses.dataclass`, `math`, `math.isfinite`.
- Callers: `core.legacy.objective_preferences`.
- Direct model references: .
- Functions: `solve_quality45:29`, `proven:25`, `s1:34`, `s2:35`, `sh:36`, `sw:37`, `score:39`, `verify:40`, `verify_rotation:54`, `rotation:57`.

## `core/model/__init__.py`

AutoShift model package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/model/engine_model.py`

Canonical hard-model assembly, same constraints as run_stage3.build_stage3.

- Imports: `core.constraints.admin_constraints`, `core.constraints.admin_constraints.add_admin_constraints`, `core.constraints.admin_constraints.add_all_request_constraints`, `core.constraints.admin_constraints.add_workforce_objective`, `core.constraints.credit_constraints`, `core.constraints.credit_constraints.add_demand_constraints`, `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_consecutive_shift_constraints`, `core.constraints.hard_constraints.add_previous_day_continuity`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_shift_transition_constraints`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`.
- Callers: `autoshift5.annual_fairness`, `autoshift5.repair`, `core.engine.autoshift_engine`, `scripts.benchmark_refactor`, `tests.test_admin`, `tests.test_admin_support`, `tests.test_checkpoint`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`, `tests.test_night_balance`, `tests.test_quality`.
- Direct model references: .
- Functions: `build_stage3:9`.

## `core/model/model_builder.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.models`, `core.data.models.MonthData`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.date`, `ortools.sat.python`, `ortools.sat.python.cp_model`.
- Callers: `autoshift5.cascade_model`, `core.constraints.hard_constraints`, `core.model.engine_model`, `core.optimization.solver`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_continuity`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_effective_inputs`, `tests.test_flexible49`, `tests.test_lns`, `tests.test_model_builder`, `tests.test_night_balance`, `tests.test_preferences`, `tests.test_quality`, `tests.test_rest_balance`, `tests.test_rotation`, `tests.test_sequences`, `tests.test_staffing`, `tests.test_transitions`.
- Direct model references: .
- Functions: `build_model:18`.

## `core/objectives/__init__.py`

AutoShift objectives package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/objectives/day_balance_checks.py`

E03: phân loại ngày theo ngày gán ca, đếm độc lập CP-SAT.

- Imports: `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.admin_policy`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `core.engine.autoshift_engine`, `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.objectives.day_balance_v2`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_rest`, `core.reporting.schedule_report`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`.
- Direct model references: .
- Functions: `day_sets:7`, `day_balance_rows:21`, `day_score:29`, `day_lower_bound:36`, `e01_lower_bound:51`.

## `core/objectives/day_balance_constraints.py`

E03: giảm max-min số ca của SHIFT, ngày lễ và cuối tuần tách riêng.

- Imports: `dataclasses`, `dataclasses.dataclass`.
- Callers: `core.objectives.day_balance_v2`, `core.optimization.objective_days`, `tests.test_day_balance`.
- Direct model references: `add`, `add_max_equality`, `add_min_equality`, `new_int_var`.
- Functions: `add_day_balance:10`.

## `core/objectives/day_balance_v2.py`

E03 v2: cận dưới theo A07, độ lệch trung bình nguyên, không phụ thuộc solver.

- Imports: `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_constraints`, `core.objectives.day_balance_constraints.add_day_balance`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.admin_policy`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.timedelta`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.optimization.objective_days_v2`, `core.optimization.objective_rest`, `core.reporting.schedule_report`, `tests.test_day_balance_v2`, `tests.test_engine`.
- Direct model references: `add`, `add_abs_equality`, `new_int_var`.
- Functions: `distribution_score:8`, `day_score_v2:14`, `day_bound:41`, `add_day_balance_v2:76`, `fixed:29`, `ideal_values:32`.

## `core/objectives/flexible_rotation.py`

E05 v4.9: short transitions, same-type streaks, rolling concentration, fairness. Only SHIFT; streak/rolling diversity only for staff with >=2 allowed types. A 7-day window is scored at its current-month end if all 7 days are known.

- Imports: `core.objectives.rest_constraints`, `core.objectives.rest_constraints.lex_objective`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.objectives.rotation_constraints`, `core.objectives.rotation_constraints.RotationModel`, `core.validation.transition_checks`, `core.validation.transition_checks.gap_minutes`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.timedelta`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `core.engine.objective_engine`, `core.optimization.objective_alns`, `core.optimization.objective_lns`, `core.reporting.excel_report`, `core.reporting.schedule_report`, `tests.test_engine`, `tests.test_flexible49`.
- Direct model references: `add`, `add_max_equality`, `new_bool_var`, `new_int_var`.
- Functions: `known_windows:16`, `flexible_rows:32`, `flexible_score:56`, `flexible_targets:61`, `add_flexible_rotation:83`, `total:87`, `both:89`, `code:38`, `code:66`, `x:96`.

## `core/objectives/night_checks.py`

E02: đánh giá số ca đêm độc lập với CP-SAT.

- Imports: `core.validation.credit_checks`, `core.validation.credit_checks.target_credit`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.objectives.night_constraints`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_night`, `core.optimization.objective_rest`, `core.reporting.schedule_report`, `tests.test_engine`, `tests.test_night_balance`.
- Direct model references: .
- Functions: `night_groups:6`, `night_rows:28`, `night_score:33`, `night_lower_bound:38`, `gap:23`.

## `core/objectives/night_constraints.py`

E02: biểu thức CP-SAT, không thêm ràng buộc cứng về mức chênh lệch.

- Imports: `core.objectives.night_checks`, `core.objectives.night_checks.night_groups`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_night`, `tests.test_night_balance`.
- Direct model references: `add`, `add_max_equality`, `add_min_equality`, `new_int_var`.
- Functions: `add_night_balance:14`.

## `core/objectives/preference_checks.py`

E06: đọc nguyện vọng tùy chọn và đánh giá độc lập với solver.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.as_date`, `core.data.data_loader.as_int`, `core.data.data_loader.rows`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.admin_policy`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.NON_SHIFT_CODES`, `core.validation.credit_checks.SHIFT_CODES`, `core.validation.credit_checks.request_map`, `dataclasses`, `dataclasses.dataclass`, `openpyxl`, `openpyxl.load_workbook`.
- Callers: `autoshift5.domain`, `autoshift5.importer`, `autoshift5.input_data`, `core.engine.autoshift_engine`, `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.objectives.preference_constraints`, `core.optimization.objective_alns`, `core.optimization.objective_lns`, `core.reporting.schedule_report`, `run_autoshift`, `tests.test_checkpoint`, `tests.test_clean_release`, `tests.test_engine`, `tests.test_flexible49`, `tests.test_preferences`, `tests.test_v50`, `tests.test_validator51`, `tests.test_validator52`, `tests.test_validator53`, `tests.test_validator54`, `tests.test_validator55`, `tests.test_validator56`, `validator.__main__`, `validator.hard_rules`.
- Direct model references: .
- Functions: `validate_preferences:21`, `load_preferences:37`, `satisfied:50`, `no_shift_code:58`, `possible_codes:64`, `preference_lower:72`, `preference_rows:77`, `preference_score:89`, `demo_preferences:93`.

## `core/objectives/preference_constraints.py`

E06: điểm phạt nguyên của nguyện vọng không được đáp ứng.

- Imports: `core.objectives.preference_checks`, `core.objectives.preference_checks.no_shift_code`, `core.validation.credit_checks`, `core.validation.credit_checks.NON_SHIFT_CODES`, `core.validation.credit_checks.request_map`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `tests.test_preferences`.
- Direct model references: `add`, `new_int_var`.
- Functions: `add_preferences:6`.

## `core/objectives/quality_checks.py`

Thống kê chất lượng lịch độc lập với solver (bước 4.1).

- Imports: `collections`, `collections.Counter`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.optimization.objective`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_night`, `core.optimization.objective_rest`, `core.reporting.schedule_report`, `tests.test_engine`, `tests.test_night_balance`, `tests.test_quality`.
- Direct model references: .
- Functions: `shift_balance_rows:17`, `shift_balance_score:27`, `workforce_score:32`, `gap:12`.

## `core/objectives/rest_bound_v2.py`

Cận từ phân bổ E03 đã khóa. Cận là theo thứ tự từ điển, không phải từng thành phần độc lập.

- Imports: `core.objectives.rest_checks`, `core.objectives.rest_checks.weekend_lower`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `tests.test_rotation`.
- Direct model references: .
- Functions: `min_touched:5`, `weekend_lower_v2:24`.

## `core/objectives/rest_checks.py`

E04: OFF theo mã lịch; cuối tuần theo giờ ca. Không coi CT/DT/BKD là OFF.

- Imports: `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `core.validation.transition_checks`, `core.validation.transition_checks.DAY`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.timedelta`.
- Callers: `autoshift5.annual`, `autoshift5.annual_fairness`, `autoshift5.cascade_model`, `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.objectives.rest_bound_v2`, `core.objectives.rest_constraints`, `core.optimization.objective_rest`, `core.reporting.schedule_report`, `tests.test_engine`, `tests.test_rest_balance`, `tests.test_rotation`, `validator.quality`.
- Direct model references: .
- Functions: `rest_windows:27`, `rest_rows:56`, `rest_scores:76`, `weekend_lower:85`, `gap:77`, `code:62`, `off:66`.

## `core/objectives/rest_constraints.py`

Mã hóa E04 bằng các biến chỉ báo chính xác hai chiều.

- Imports: `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_windows`, `core.validation.credit_checks`, `core.validation.credit_checks.request_map`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `autoshift5.quality_model`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.objectives.flexible_rotation`, `core.objectives.rotation_constraints`, `core.optimization.objective_rest`, `tests.test_rest_balance`.
- Direct model references: `add`, `add_max_equality`, `add_min_equality`, `new_bool_var`, `new_int_var`.
- Functions: `lex_objective:15`, `add_rest_balance:23`, `both:27`, `total:32`, `maximum:34`, `gap:39`, `off:45`, `no_shift:49`.

## `core/objectives/rotation_checks.py`

E05: chỉ đếm chuyển loại ca giữa hai ngày ghi lịch liên tiếp, SHIFT.

- Imports: `core.validation.transition_checks`, `core.validation.transition_checks.gap_minutes`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.timedelta`.
- Callers: `autoshift5.annual_fairness`, `autoshift5.cascade_model`, `autoshift5.repair`, `autoshift5.validation`, `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.objectives.flexible_rotation`, `core.objectives.rotation_constraints`, `core.optimization.lns_neighborhood`, `core.reporting.schedule_report`, `tests.test_rotation`, `validator.quality`.
- Direct model references: .
- Functions: `preferred_rest_minutes:14`, `rotation_rows:21`, `rotation_score:41`.

## `core/objectives/rotation_constraints.py`

E05: biến chỉ báo chính xác cho các cặp chuyển ca khác loại.

- Imports: `core.objectives.rest_constraints`, `core.objectives.rest_constraints.lex_objective`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.transition_checks`, `core.validation.transition_checks.gap_minutes`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.timedelta`.
- Callers: `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.objectives.flexible_rotation`, `tests.test_rotation`.
- Direct model references: `add`, `add_max_equality`, `add_min_equality`, `new_bool_var`, `new_int_var`.
- Functions: `add_rotation_balance:15`, `total:18`.

## `core/objectives/soft_constraints.py`

Bước 4.1: các biến đo cân bằng loại ca của SHIFT.

- Imports: `dataclasses`, `dataclasses.dataclass`.
- Callers: `autoshift5.cascade_model`, `autoshift5.quality_model`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.objective`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_night`, `tests.test_night_balance`, `tests.test_quality`.
- Direct model references: `add`, `add_max_equality`, `add_min_equality`, `new_int_var`.
- Functions: `add_shift_balance:13`.

## `core/optimization/__init__.py`

AutoShift optimization package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/optimization/adaptive_policy.py`

Search allocation only; no CP-SAT dependency and no business rules.

- Imports: `core.engine.checkpoint`, `core.engine.checkpoint.SCHEMA`, `core.engine.checkpoint.digest`, `core.optimization.lns_neighborhood`, `core.optimization.lns_neighborhood.NEW_CORE`, `dataclasses`, `dataclasses.asdict`, `dataclasses.dataclass`, `hashlib`, `math`, `math.isfinite`, `pathlib`, `pathlib.Path`.
- Callers: `core.engine.engine_checkpoint`, `core.optimization.objective_alns`, `tests.test_adaptive`.
- Direct model references: .
- Functions: `previous_fingerprints:14`, `weight:38`, `__init__:44`, `select:52`, `iteration:59`, `record:64`, `remaining_local:75`, `reason:79`, `summary:82`.

## `core/optimization/lns_neighborhood.py`

LNS neighborhoods, no OR-Tools dependency. Coordinates are (employee, date).

- Imports: `core.engine.checkpoint`, `core.engine.checkpoint.SCHEMA`, `core.engine.checkpoint.digest`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.transition_checks`, `core.validation.transition_checks.gap_minutes`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.asdict`, `dataclasses.dataclass`, `datetime`, `datetime.timedelta`, `hashlib`, `pathlib`, `pathlib.Path`, `random`.
- Callers: `core.engine.engine_checkpoint`, `core.optimization.adaptive_policy`, `core.optimization.objective_alns`, `core.optimization.objective_lns`, `tests.test_adaptive`, `tests.test_lns`.
- Direct model references: .
- Functions: `legacy_fingerprints:12`, `make_rng:36`, `rotation_targets:41`, `choose_neighborhood:61`.

## `core/optimization/objective.py`

Giải theo tầng ưu tiên, giữ nguyên kết quả mục tiêu giai đoạn 3.

- Imports: `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.quality_checks.workforce_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_night`, `tests.test_quality`.
- Direct model references: .
- Functions: `workforce_terms:19`, `lock_workforce:24`, `_scores:31`, `solve_shift_quality:38`.

## `core/optimization/objective_alns.py`

Adaptive LNS followed by unrestricted search. Only global proof is reusable.

- Imports: `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.flexible_targets`, `core.objectives.preference_checks`, `core.objectives.preference_checks.preference_rows`, `core.optimization.adaptive_policy`, `core.optimization.adaptive_policy.AdaptivePolicy`, `core.optimization.lns_neighborhood`, `core.optimization.lns_neighborhood.choose_neighborhood`, `core.optimization.lns_neighborhood.make_rng`, `core.optimization.lns_neighborhood.rotation_targets`, `core.optimization.objective_days`, `core.optimization.objective_days.solve_to_bound`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.objective_lex_v2.scalar`, `core.optimization.objective_lns`, `core.optimization.objective_lns.clone_neighborhood`, `core.optimization.objective_lns.refine_lns`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `time`, `time.perf_counter`.
- Callers: `core.engine.objective_engine`, `tests.test_adaptive`.
- Direct model references: .
- Functions: `refine_alns:14`.

## `core/optimization/objective_day_v2.py`

E03: thử nghiệm đạt cận trên bản sao; fallback không khóa nhầm ràng buộc thử.

- Imports: `core.optimization.objective_days`, `core.optimization.objective_days.refine_bounded`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `time`, `time.perf_counter`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.objective_days_v2`, `tests.test_day_balance_v2`.
- Direct model references: `add`, `add_allowed_assignments`, `clear_hints`, `clear_objective`, `get_int_var_from_proto_index`, `new_bool_var`.
- Functions: `ideal_trial:9`, `refine_day:34`, `var:12`.

## `core/optimization/objective_days.py`

Bước 4.3: tối ưu phân cấp + cận dưới + callback dừng sớm. Không thay đổi solver/runner cũ. Mỗi tầng giữ điểm đạt được, không khóa lịch.

- Imports: `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_lower_bound`, `core.objectives.day_balance_checks.day_score`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_checks.e01_lower_bound`, `core.objectives.day_balance_constraints`, `core.objectives.day_balance_constraints.add_day_balance`, `core.objectives.night_checks`, `core.objectives.night_checks.night_lower_bound`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective`, `core.optimization.objective.lock_workforce`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.hint`, `core.optimization.objective_night.score_workforce`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.dataclass`, `math`, `math.isfinite`, `ortools.sat.python`, `ortools.sat.python.cp_model`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.objective_alns`, `core.optimization.objective_day_v2`, `core.optimization.objective_days_v2`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lns`, `core.optimization.objective_rest`, `tests.test_day_balance`.
- Direct model references: .
- Functions: `solve_to_bound:26`, `refine_bounded:37`, `solve_quality43:88`, `__init__:19`, `on_solution_callback:21`, `proven:82`, `verify:97`, `s1:101`, `s2:102`, `sh:103`, `sw:104`.

## `core/optimization/objective_days_v2.py`

4.3.1: giữ engine E01/E02, nâng cấp hai tầng E03.

- Imports: `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_checks.e01_lower_bound`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.add_day_balance_v2`, `core.objectives.day_balance_v2.day_bound`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.night_checks`, `core.objectives.night_checks.night_lower_bound`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective`, `core.optimization.objective.lock_workforce`, `core.optimization.objective_day_v2`, `core.optimization.objective_day_v2.refine_day`, `core.optimization.objective_days`, `core.optimization.objective_days.refine_bounded`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.score_workforce`, `core.optimization.solver`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.dataclass`, `math`, `math.isfinite`.
- Callers: `core.legacy.objective_rotation`, `core.optimization.objective_rest`, `tests.test_day_balance_v2`.
- Direct model references: .
- Functions: `solve_quality431:33`, `proven:27`, `verify:43`, `s1:47`, `s2:48`, `sh:49`, `sw:50`.

## `core/optimization/objective_lex_v2.py`

Refine với cận từ điển, clone thử nghiệm, incumbent và ngân sách chung.

- Imports: `core.optimization.objective_days`, `core.optimization.objective_days.solve_to_bound`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.hint`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `time`, `time.perf_counter`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.optimization.objective_alns`, `core.optimization.objective_lns`, `tests.test_rotation`.
- Direct model references: `add`, `clone`, `minimize`.
- Functions: `scalar:9`, `refine_lex:17`, `finish:22`.

## `core/optimization/objective_lns.py`

Search-only enhancement. Restricted solves never prove global optimality.

- Imports: `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.flexible_targets`, `core.objectives.preference_checks`, `core.objectives.preference_checks.preference_rows`, `core.optimization.lns_neighborhood`, `core.optimization.lns_neighborhood.choose_neighborhood`, `core.optimization.lns_neighborhood.make_rng`, `core.optimization.lns_neighborhood.rotation_targets`, `core.optimization.objective_days`, `core.optimization.objective_days.solve_to_bound`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.objective_lex_v2.scalar`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.hint`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `dataclasses`, `dataclasses.replace`, `time`, `time.perf_counter`.
- Callers: `core.optimization.objective_alns`, `tests.test_lns`.
- Direct model references: `add`, `clear_hints`, `clear_objective`, `get_int_var_from_proto_index`.
- Functions: `clone_neighborhood:13`, `refine_lns:24`.

## `core/optimization/objective_night.py`

Bước 4.2: chuỗi tối ưu stage 3 -> E01 -> E02, tái sử dụng các module 4.1.

- Imports: `core.objectives.night_checks`, `core.objectives.night_checks.night_lower_bound`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.quality_checks.workforce_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective`, `core.optimization.objective.lock_workforce`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `dataclasses`, `dataclasses.dataclass`, `math`, `math.isfinite`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_preferences`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`, `core.optimization.objective_alns`, `core.optimization.objective_day_v2`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lns`, `core.optimization.objective_rest`, `tests.test_adaptive`, `tests.test_lns`, `tests.test_night_balance`.
- Direct model references: .
- Functions: `flag:29`, `score_workforce:35`, `hint:41`, `refine:48`, `solve_quality42:66`, `verify_workforce:75`, `s1:77`, `s2:78`, `verify:86`.

## `core/optimization/objective_rest.py`

Tái dùng engine 4.3.1, thêm hai tầng E04. Không sửa code nền.

- Imports: `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.night_checks`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rest_checks.weekend_lower`, `core.objectives.rest_constraints`, `core.objectives.rest_constraints.add_rest_balance`, `core.optimization.objective_days`, `core.optimization.objective_days.refine_bounded`, `core.optimization.objective_days_v2`, `core.optimization.objective_days_v2.Quality431`, `core.optimization.objective_days_v2.solve_quality431`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.objective_night.flag`, `core.optimization.objective_night.hint`, `core.optimization.objective_night.score_workforce`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.dataclass`, `dataclasses.replace`, `math`, `math.isfinite`, `time`, `time.perf_counter`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.legacy.objective_rotation`.
- Direct model references: `add`, `clear_objective`, `get_int_var_from_proto_index`.
- Functions: `refine_rest:25`, `solve_quality44:58`, `proven:21`, `s1:63`, `s2:64`, `sh:65`, `sw:66`, `score:68`, `verify:69`.

## `core/optimization/solver.py`

See public functions and callers below.

- Imports: `core.model.model_builder`, `core.model.model_builder.ScheduleModel`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.date`, `ortools.sat.python`, `ortools.sat.python.cp_model`.
- Callers: `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.optimization.objective`, `core.optimization.objective_alns`, `core.optimization.objective_day_v2`, `core.optimization.objective_days`, `core.optimization.objective_days_v2`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lns`, `core.optimization.objective_night`, `core.optimization.objective_rest`, `tests.reference_stage3`, `tests.test_adaptive`, `tests.test_admin`, `tests.test_checkpoint`, `tests.test_continuity`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_lns`, `tests.test_model_builder`, `tests.test_night_balance`, `tests.test_quality`, `tests.test_rest_balance`, `tests.test_rotation`, `tests.test_sequences`, `tests.test_staffing`, `tests.test_transitions`.
- Direct model references: .
- Functions: `solve:15`.

## `core/reporting/__init__.py`

AutoShift reporting package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/reporting/excel_report.py`

4.9: six-sheet 6.1-style roster export. Schedule is the canonical grid. OFF remains explicit in Schedule; presentation formulas hide it only in Lich truc. All snapshots are labeled, and existing files are not overwritten.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.calendar_states`, `core.data.effective_staff.employee_on`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.flexible_rows`, `datetime`, `datetime.datetime`, `io`, `io.BytesIO`, `openpyxl`, `openpyxl.Workbook`, `openpyxl.formatting.rule`, `openpyxl.formatting.rule.FormulaRule`, `openpyxl.styles`, `openpyxl.styles.Alignment`, `openpyxl.styles.Border`, `openpyxl.styles.Font`, `openpyxl.styles.PatternFill`, `openpyxl.styles.Side`, `openpyxl.utils`, `openpyxl.utils.get_column_letter`, `openpyxl.worksheet.datavalidation`, `openpyxl.worksheet.datavalidation.DataValidation`, `openpyxl.worksheet.page`, `openpyxl.worksheet.page.PageMargins`, `pathlib`, `pathlib.Path`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `autoshift5.business_api`, `autoshift5.reporting`, `run_autoshift`, `tests.test_flexible49`, `validator.__main__`.
- Direct model references: .
- Functions: `fill:22`, `title:23`, `header:30`, `body:35`, `widths:40`, `code_colors:43`, `write_full_report:49`.

## `core/reporting/schedule_report.py`

Validated result data and console presentation. No checkpoint writes here.

- Imports: `core.engine.engine_config`, `core.engine.engine_config.KEYS`, `core.engine.engine_config.STAGES`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.day_bound`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.flexible_rows`, `core.objectives.flexible_rotation.flexible_score`, `core.objectives.night_checks`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.preference_checks`, `core.objectives.preference_checks.preference_rows`, `core.objectives.preference_checks.preference_score`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.quality_checks.workforce_score`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.dataclass`.
- Callers: `core.engine.autoshift_engine`, `run_autoshift`, `tests.test_clean_release`, `tests.test_engine`.
- Direct model references: .
- Functions: `collect_report:38`, `print_layers:64`, `print_report:75`.

## `core/validation/__init__.py`

AutoShift validation package.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `core/validation/admin_checks.py`

Giai đoạn 3: chính sách ADMIN và kiểm tra độc lập với CP-SAT.

- Imports: `collections`, `collections.Counter`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.admin_support_allowed`, `core.data.effective_staff.employee_on`, `core.validation.credit_checks`, `core.validation.credit_checks.NON_SHIFT_CODES`, `core.validation.credit_checks.SHIFT_CODES`, `core.validation.credit_checks.check_work_credit`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.date`.
- Callers: `autoshift5.annual_fairness`, `autoshift5.replan_api`, `core.constraints.admin_constraints`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_v2`, `core.objectives.preference_checks`, `core.optimization.objective`, `core.optimization.objective_night`, `core.reporting.schedule_report`, `scripts.benchmark_refactor`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_admin_support`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`, `tests.test_night_balance`, `tests.test_quality`, `validator.hard_rules`.
- Direct model references: .
- Functions: `admin_policy:17`, `admin_allowed:34`, `validate_support_permissions:41`, `validate_admin_requests:59`, `check_admin_credits:99`, `shifts:90`, `total:92`, `excess:94`, `missing:96`.

## `core/validation/credit_checks.py`

Bước 2.6: dữ liệu nhu cầu, yêu cầu cá nhân và kiểm tra công độc lập solver.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.data.work_codes`, `core.data.work_codes.WORK_CREDIT`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.date`, `datetime.timedelta`.
- Callers: `autoshift5.annual`, `autoshift5.annual_fairness`, `autoshift5.business`, `autoshift5.cascade_model`, `autoshift5.importer`, `autoshift5.input_data`, `autoshift5.repair`, `autoshift5.repair_balance`, `autoshift5.repair_balance_context`, `autoshift5.replan`, `autoshift5.replan_api`, `autoshift5.replan_objectives`, `autoshift5.services`, `autoshift5.year_balance`, `autoshift5.year_balance_cp`, `autoshift5.year_metrics`, `core.constraints.admin_constraints`, `core.constraints.credit_constraints`, `core.data.overtime`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.model.engine_model`, `core.objectives.day_balance_checks`, `core.objectives.night_checks`, `core.objectives.preference_checks`, `core.objectives.preference_constraints`, `core.objectives.rest_checks`, `core.objectives.rest_constraints`, `core.reporting.schedule_report`, `core.validation.admin_checks`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_clean_release`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_engine`, `tests.test_night_balance`, `tests.test_quality`, `tests.test_v50`, `validator.hard_rules`.
- Direct model references: .
- Functions: `demand_requirements:36`, `request_map:69`, `target_credit:88`, `check_work_credit:92`, `check_credits:98`, `check_staffing:133`, `total:24`, `excess:28`, `missing:32`.

## `core/validation/sequence_checks.py`

Dữ liệu lịch sử và bộ kiểm tra độc lập chuỗi ca B01/B03/B05.

- Imports: `datetime`, `datetime.timedelta`.
- Callers: `autoshift5.cascade_model`, `autoshift5.year_balance`, `core.constraints.hard_constraints`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.reporting.schedule_report`, `core.validation.transition_checks`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_night_balance`, `tests.test_quality`, `tests.test_sequences`, `validator.hard_rules`, `validator.working_time`.
- Direct model references: .
- Functions: `sequence_limits:8`, `history_codes:18`, `check_sequences:33`.

## `core/validation/transition_checks.py`

B02/B04/B05: giờ ca theo ngày ghi lịch; kiểm tra nghỉ giữa các ca trực.

- Imports: `core.validation.sequence_checks`, `core.validation.sequence_checks.SHIFT_CODES`, `core.validation.sequence_checks.history_codes`, `core.validation.sequence_checks.sequence_limits`, `dataclasses`, `dataclasses.dataclass`, `datetime`, `datetime.datetime`, `datetime.time`, `datetime.timedelta`, `re`.
- Callers: `autoshift5.annual`, `autoshift5.annual_fairness`, `autoshift5.cascade_model`, `autoshift5.domain`, `autoshift5.repair`, `autoshift5.schedule_sources`, `autoshift5.validation`, `autoshift5.year_balance`, `autoshift5.year_metrics`, `core.constraints.hard_constraints`, `core.engine.objective_engine`, `core.legacy.objective_resume`, `core.objectives.flexible_rotation`, `core.objectives.rest_checks`, `core.objectives.rotation_checks`, `core.objectives.rotation_constraints`, `core.optimization.lns_neighborhood`, `core.reporting.schedule_report`, `tests.reference_stage3`, `tests.test_admin`, `tests.test_credits`, `tests.test_day_balance`, `tests.test_day_balance_v2`, `tests.test_night_balance`, `tests.test_quality`, `tests.test_transitions`, `validator.hard_rules`, `validator.quality`, `validator.working_time`.
- Direct model references: .
- Functions: `_clock:17`, `transition_config:24`, `gap_minutes:67`, `forbidden_pairs:71`, `check_transitions:77`.

## `migrations/env.py`

See public functions and callers below.

- Imports: `alembic`, `alembic.context`, `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.make_engine`, `autoshift5.models`, `autoshift5.models.Base`.
- Callers: .
- Direct model references: .
- Functions: .

## `migrations/schema.py`

Apply frozen migration DDL without sqlite executescript's implicit commit.

- Imports: `pathlib`, `pathlib.Path`, `sqlite3`, `sqlite3.complete_statement`.
- Callers: `migrations.versions.0001_autoshift5`, `migrations.versions.0002_business_lifecycle`, `migrations.versions.0004_v1_publications`, `migrations.versions.0005_v1_reopens`, `migrations.versions.0006_annual_revisions`, `migrations.versions.0007_overtime`, `migrations.versions.0008_admin_support`.
- Direct model references: .
- Functions: `apply_schema:6`.

## `migrations/versions/0001_autoshift5.py`

AutoShift 5 initial normalized schema and immutable schedule guards.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:15`.

## `migrations/versions/0002_business_lifecycle.py`

Add explicit business lifecycle without guessing leadership approvals.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:20`.

## `migrations/versions/0003_reserved.py`

Reserved revision retained for databases upgraded during workflow development.  The unused amendment workflow was withdrawn before release. No business data was created by it. Revision 0004 installs the provisional-publication workflow.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: `upgrade:10`, `downgrade:14`.

## `migrations/versions/0004_v1_publications.py`

Publish provisional V1 repeatedly, then finalize once to initialize V2.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:15`.

## `migrations/versions/0005_v1_reopens.py`

Explicit recovery of finalized V1, preserving prior V1 and operational history.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:15`.

## `migrations/versions/0006_annual_revisions.py`

Annual V0 manifests; existing versions and snapshots remain append-only.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:15`.

## `migrations/versions/0007_overtime.py`

Confirmed outside-duty minutes and configurable shift allowances.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:15`.

## `migrations/versions/0008_admin_support.py`

Global ADMIN support defaults and inclusive dated exceptions.

- Imports: `alembic`, `alembic.op`, `autoshift5.db`, `autoshift5.db.install_guards`, `migrations.schema`, `migrations.schema.apply_schema`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:15`.

## `migrations/versions/0009_schedule_sources.py`

One stored V0 pointer and relational guards. No schedule history is rewritten.

- Imports: `alembic`, `alembic.op`, `autoshift5.db_guards`, `autoshift5.db_guards.install_guards`, `re`.
- Callers: .
- Direct model references: .
- Functions: `upgrade:9`, `downgrade:25`.

## `run_autoshift.py`

AutoShift: stable command-line entry point. Clean release.

- Imports: `argparse`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.autoshift_engine`, `core.engine.autoshift_engine.run_schedule`, `core.engine.checkpoint`, `core.engine.checkpoint.checkpoint_path`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `core.objectives.preference_checks`, `core.objectives.preference_checks.demo_preferences`, `core.objectives.preference_checks.load_preferences`, `core.reporting.excel_report`, `core.reporting.excel_report.write_full_report`, `core.reporting.schedule_report`, `core.reporting.schedule_report.print_layers`, `core.reporting.schedule_report.print_report`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `json`, `pathlib`, `pathlib.Path`, `validator.engine_gate`, `validator.engine_gate.ValidationRejected`.
- Callers: `tests.test_engine`, `tests.test_validator56`.
- Direct model references: .
- Functions: `build_parser:10`, `options_from_args:41`, `main:50`.

## `scripts/audit_project.py`

Inventory tracked Python, static/lazy/dynamic imports, routes and dependency cycles.

- Imports: `argparse`, `ast`, `collections`, `collections.defaultdict`, `json`, `pathlib`, `pathlib.Path`, `subprocess`.
- Callers: `scripts.document_reference`, `tests.test_refactor_architecture`.
- Direct model references: .
- Functions: `module_graph:10`, `main:51`, `visit:34`.

## `scripts/benchmark_annual.py`

Real 12-month CP-SAT benchmark, explicitly declared synthetic inputs. No fixed current-month requests: all 6,588 employee/date assignments are solved.

- Imports: `autoshift5`, `autoshift5.annual`, `autoshift5.annual.annual_statistics`, `autoshift5.annual.confirm_plan`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.models`, `autoshift5.reporting`, `autoshift5.reporting.export_annual`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.worker`, `autoshift5.worker.execute`, `datetime`, `datetime.datetime`, `json`, `pathlib`, `pathlib.Path`, `sys`, `tests.test_v50`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `time`, `time.perf_counter`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: `AnnualPlan`.
- Functions: .

## `scripts/benchmark_api.py`

Same read-only snapshot, SQL count and median latency across checkouts.

- Imports: `argparse`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.db`, `autoshift5.db.backup`, `autoshift5.migration_service`, `autoshift5.migration_service.upgrade_database`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `json`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.event`, `statistics`, `sys`, `tempfile`, `time`.
- Callers: .
- Direct model references: .
- Functions: `main:6`, `record:26`.

## `scripts/benchmark_business.py`

Reproducible comparison against an explicitly supplied checkout; synthetic fixtures, real solver.

- Imports: `argparse`, `autoshift5`, `autoshift5.annual`, `autoshift5.annual.confirm_plan`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.db`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.RequestBatch`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `datetime`, `datetime.date`, `datetime.datetime`, `json`, `pathlib`, `pathlib.Path`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sys`, `tempfile`, `tests.test_v50`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `time`.
- Callers: .
- Direct model references: `AnnualPlan`, `PlanningMonth`, `Request`.
- Functions: .

## `scripts/benchmark_refactor.py`

Deterministic single-worker CP and independent nine-layer vectors.  This measures hard-model/workforce optimization. It does not claim global optimality of later quality tiers; benchmark_business exercises full workflows. No names, assignments or other personal data are written to the result.

- Imports: `argparse`, `autoshift5.domain`, `autoshift5.domain.deserialize`, `autoshift5.domain.serialize`, `contextlib`, `contextlib.closing`, `core.data.models`, `core.data.models.Request`, `core.engine.checkpoint`, `core.engine.checkpoint.digest`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `hashlib`, `json`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `pathlib`, `pathlib.Path`, `random`, `sqlite3`, `statistics`, `sys`, `tests.test_admin_support`, `tests.test_admin_support.admin_fixture`, `tests.test_v50`, `tests.test_v50.fixture`, `time`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`.
- Callers: .
- Direct model references: .
- Functions: `main:14`.

## `scripts/benchmark_replan.py`

Reproducible synthetic comparison; never accesses the production database.

- Imports: `autoshift5`, `autoshift5.cascade_model`, `autoshift5.cascade_model.previous_with`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.models`, `autoshift5.replan`, `autoshift5.replan.ReplanInput`, `autoshift5.replan.StaffChange`, `autoshift5.replan.enqueue`, `autoshift5.replan.frames_for`, `autoshift5.replan.result_codes`, `autoshift5.replan_worker`, `autoshift5.replan_worker.objective_for`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.worker`, `autoshift5.worker.execute`, `contextlib`, `contextlib.ExitStack`, `core.engine.autoshift_engine`, `core.engine.autoshift_engine.run_schedule`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `dataclasses`, `dataclasses.replace`, `json`, `pathlib`, `pathlib.Path`, `tempfile`, `tempfile.TemporaryDirectory`, `tests.test_v50`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `time`, `time.perf_counter`.
- Callers: .
- Direct model references: `AnnualPlan`, `SolverRun`.
- Functions: `main:20`, `report:44`.

## `scripts/check_cascade_copy.py`

Diagnostic only: use an explicitly supplied backup, never the live database.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.models`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.worker`, `autoshift5.worker.execute`, `json`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.select`, `sys`.
- Callers: .
- Direct model references: `PlanningMonth`.
- Functions: .

## `scripts/check_database.py`

Read-only relational, JSON-reference, snapshot and grid integrity checks.

- Imports: `argparse`, `autoshift5`, `autoshift5.db`, `autoshift5.db.make_engine`, `autoshift5.domain`, `autoshift5.domain.CODES`, `autoshift5.domain.deserialize`, `autoshift5.domain.digest`, `autoshift5.models`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.version_frames`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `json`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.orm`, `sqlalchemy.orm.Session`, `sqlalchemy.select`, `sys`.
- Callers: .
- Direct model references: `AnnualRevision`, `Base`, `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `ScheduleVersion`, `SolverRun`.
- Functions: `inspect:14`, `main:50`.

## `scripts/document_reference.py`

Regenerate source-derived handover appendices; never reads the live DB.

- Imports: `argparse`, `ast`, `autoshift5`, `autoshift5.models`, `pathlib`, `pathlib.Path`, `re`, `scripts.audit_project`, `scripts.audit_project.module_graph`, `subprocess`, `sys`, `validator.catalog`, `validator.catalog.RULES`.
- Callers: .
- Direct model references: `Base`.
- Functions: `cell:11`, `replace_section:14`, `schema:19`, `rules:78`, `modules:96`, `test_reference:114`, `change_reference:156`, `tests:79`.

## `scripts/integration_december.py`

Exercise the real HTTP API + owned worker against the imported December data. Creates an explicitly labeled DT test request; preserves all source versions/files.

- Imports: `autoshift5.db`, `autoshift5.db.ROOT`, `datetime`, `datetime.datetime`, `datetime.timezone`, `httpx`, `json`, `pathlib`, `pathlib.Path`, `sys`, `time`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: .
- Functions: `get:18`, `post:20`.

## `scripts/run_tests.py`

UTF-8 test runner retaining exact result counts and elapsed time.

- Imports: `json`, `pathlib`, `pathlib.Path`, `sys`, `time`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: .

## `scripts/run_year_balance_review.py`

Create a reviewable BALANCE draft through the local API; never confirm it.

- Imports: `argparse`, `json`, `pathlib`, `pathlib.Path`, `sys`, `time`, `urllib.request`.
- Callers: .
- Direct model references: .
- Functions: `get:7`.

## `scripts/seed_admin_support_e2e.py`

Create an isolated April/May/June fixture with five ADMIN, never the live DB.

- Imports: `autoshift5.business`, `autoshift5.business.approve`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.db`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.repository`, `autoshift5.repository.snapshot`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `pathlib`, `pathlib.Path`, `tests.test_admin_support`, `tests.test_admin_support.admin_fixture`, `tests.test_v50`, `tests.test_v50.seed_month`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: .
- Functions: `main:15`.

## `scripts/seed_business_e2e.py`

Create a new isolated browser fixture; never read or modify the live DB.

- Imports: `autoshift5.db`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.repository`, `autoshift5.repository.snapshot`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `pathlib`, `pathlib.Path`, `tests.test_v50`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: .
- Functions: `main:12`.

## `scripts/seed_replan_e2e.py`

Create an isolated frozen V0 fixture for browser testing REPLAN.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.models`, `autoshift5.services`, `autoshift5.services.Service`, `pathlib`, `pathlib.Path`, `tests.test_v50`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: `AnnualPlan`.
- Functions: .

## `scripts/upgrade_business.py`

Back up, migrate and verify existing tables through the shared use case.

- Imports: `autoshift5.db`, `autoshift5.db.DEFAULT_DB`, `autoshift5.db.ROOT`, `autoshift5.migration_service`, `autoshift5.migration_service.inventory`, `autoshift5.migration_service.upgrade_database`, `json`.
- Callers: .
- Direct model references: .
- Functions: `main:7`.

## `scripts/verify_project.py`

One sequential backend/frontend/SQLite/browser QA entry point.  Never starts a browser against the live DB or kills an existing listener. Use --skip-backend only when its full log has already been captured separately.

- Imports: `argparse`, `json`, `os`, `pathlib`, `pathlib.Path`, `shutil`, `socket`, `subprocess`, `sys`, `time`, `urllib.request`.
- Callers: .
- Direct model references: .
- Functions: `main:12`, `run:21`.

## `tests/__init__.py`

See public functions and callers below.

- Imports: .
- Callers: .
- Direct model references: .
- Functions: .

## `tests/reference_stage3.py`

See public functions and callers below.

- Imports: `argparse`, `core.constraints.admin_constraints`, `core.constraints.admin_constraints.add_admin_constraints`, `core.constraints.admin_constraints.add_all_request_constraints`, `core.constraints.admin_constraints.add_workforce_objective`, `core.constraints.credit_constraints`, `core.constraints.credit_constraints.add_demand_constraints`, `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_consecutive_shift_constraints`, `core.constraints.hard_constraints.add_previous_day_continuity`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_shift_transition_constraints`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.data.calendar_utils`, `core.data.calendar_utils.standard_credit`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.credit_checks.request_map`, `core.validation.credit_checks.target_credit`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `pathlib`, `pathlib.Path`.
- Callers: `tests.test_engine`.
- Direct model references: .
- Functions: `build_stage3:20`.

## `tests/test_adaptive.py`

See public functions and callers below.

- Imports: `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.engine.checkpoint`, `core.engine.checkpoint.fingerprints`, `core.optimization.adaptive_policy`, `core.optimization.adaptive_policy.ADAPTIVE_CORE`, `core.optimization.adaptive_policy.AdaptivePolicy`, `core.optimization.adaptive_policy.previous_fingerprints`, `core.optimization.lns_neighborhood`, `core.optimization.lns_neighborhood.NEW_CORE`, `core.optimization.lns_neighborhood.Neighborhood`, `core.optimization.lns_neighborhood.choose_neighborhood`, `core.optimization.objective_alns`, `core.optimization.objective_alns.refine_alns`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `ortools`, `pathlib`, `pathlib.Path`, `random`, `tempfile`, `tempfile.TemporaryDirectory`, `test_lns`, `test_lns.ModelTests`, `unittest`, `unittest.mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: .
- Functions: `test_explore_each:15`, `test_no_target:19`, `test_extend_budget_and_reserve:21`, `test_high_fraction_capped:26`, `test_stall:28`, `test_improve_resets_stall_and_lex:33`, `test_weight_prefers_productive:40`, `test_widen_and_mode:45`, `test_remaining_and_invalid:49`, `test_hash_migration_exact:54`, `test_reach_bound_and_lock:76`, `test_local_infeasible_not_proof:86`.

## `tests/test_admin.py`

See public functions and callers below.

- Imports: `core.constraints.admin_constraints`, `core.constraints.admin_constraints.add_admin_constraints`, `core.constraints.admin_constraints.add_all_request_constraints`, `core.constraints.admin_constraints.add_workforce_objective`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.admin_policy`, `core.validation.admin_checks.check_admin_credits`, `core.validation.admin_checks.validate_admin_requests`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `fixture:17`, `assignments:25`, `test_allowed_days_shifts:30`, `test_holiday_toggle:37`, `test_disabled:43`, `test_invalid_config:47`, `test_admin_t_replaced:52`, `test_special_codes_override_t:59`, `test_holiday_credit:65`, `test_validator_illegal_admin:71`, `test_cap_and_fixed_request:75`, `test_fixed_admin_holiday_disabled:82`, `model:89`, `test_no_admin_when_no_excess:99`, `test_admin_reduces_excess:104`, `test_admin_disabled_even_if_excess:110`, `test_support_if_staffing_impossible_without_admin:117`, `test_fixed_admin:122`, `test_integration_sample:127`.

## `tests/test_admin_support.py`

Dated ADMIN rights: independent checks, real solvers and immutable official grids.

- Imports: `autoshift5`, `autoshift5.admin_support`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.replan`, `autoshift5.replan.ReplanInput`, `autoshift5.replan.confirm`, `autoshift5.replan.enqueue`, `autoshift5.replan.manifest`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.Revision`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.admin_support_allowed`, `core.data.models`, `core.data.models.Employee`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.admin_policy`, `core.validation.admin_checks.validate_support_permissions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `sqlalchemy`, `sqlalchemy.func`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `validator.quality`, `validator.quality.validate_quality`.
- Callers: `scripts.benchmark_refactor`, `scripts.seed_admin_support_e2e`, `tests.test_read_views`.
- Direct model references: `AdminSupportDefault`, `AdminSupportException`, `AnnualPlan`, `AuditLog`, `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `RuleProfile`, `ScheduleVersion`.
- Functions: `admin_fixture:26`, `seed_admin:41`, `test_legacy_permissions_unchanged_when_no_personal_setting:51`, `test_three_to_five_admins_in_april_may_then_three_in_june:59`, `test_disabling_exception_restores_default_and_checks_endpoints:76`, `test_conflicting_overlap_shared_endpoint_rejected_atomically_same_value_allowed:85`, `test_snapshot_and_official_v1_v2_preserved_with_conflict_warning:96`, `test_swap_uses_live_rights_even_when_approved_snapshot_allowed_admin:110`, `test_solver_and_validator_agree_on_forbidden_admin_all_shifts:122`, `test_monthly_repair_removes_forbidden_support_and_preserves_baseline:139`, `test_cascade_repairs_both_affected_months:151`, `test_replan_rights_only_creates_revision_without_per_month_config_copy:161`, `test_api_boundaries_invalid_intervals_stale_and_crud:176`, `test_invalid_snapshot_overlap_fails_config_validation:195`.

## `tests/test_business_lifecycle.py`

Integration tests on SQLite and the real independent Validator.

- Imports: `alembic`, `alembic.command`, `alembic.config`, `alembic.config.Config`, `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.now`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `copy`, `copy.deepcopy`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `sqlalchemy`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.select`, `sqlalchemy.text`, `tests.test_v50`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: `Assignment`, `BusinessSchedule`, `OperationalAssignment`, `ScheduleVersion`, `SwapLog`.
- Functions: `test_valid_local_swap_cannot_break_published_next_month_carry:15`, `test_check_grid_respects_configured_demand_leaders_and_carry:30`, `test_exact_night_ledger_example_6_5_is_not_operational_8_3:46`, `test_december_to_january_boundary_uses_operational_tail:68`, `test_backend_api_refresh_persists_and_year_metrics_ignore_v2:81`, `test_failed_transaction_rolls_back_assignments_revision_and_audit:98`, `prepare:110`, `proposal:118`, `test_approval_swap_idempotency_and_ledger_isolation:121`, `test_invalid_proposal_and_stale_revision_leave_no_writes:139`, `test_four_cell_swap_and_boundary_reads_v2:150`, `test_approved_v1_cannot_be_replaced_and_missing_carry_is_na:165`, `test_migration_keeps_legacy_approval_unknown:174`.

## `tests/test_cascade.py`

Real linked CP-SAT, independent boundary validation, atomic publication.

- Imports: `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.cascade`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade.solve_cascade`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_service`, `autoshift5.cascade_service.confirm_cascade`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.require`, `autoshift5.schemas`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.LockInput`, `autoshift5.schemas.RequestBatch`, `autoshift5.worker`, `autoshift5.worker.execute`, `core.data.models`, `core.data.models.Request`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `sqlalchemy`, `sqlalchemy.func`, `sqlalchemy.select`, `test_v50`, `test_v50.ASOF`, `test_v50.DBCase`, `test_v50.fixture`, `test_v50.seed_month`.
- Callers: .
- Direct model references: `PlanningMonth`, `Request`, `ScheduleVersion`.
- Functions: `test_full_code_quality_matches_independent_across_variable_seam:23`, `test_cancellation_does_not_report_infeasible:47`, `prepare:54`, `run_linked:63`, `test_fresh_repairs_next_minimally_protects_third_and_confirms_atomically:70`, `test_zero_horizon_and_locked_required_cell_never_save_partial:96`, `test_changed_revision_rejects_entire_approval:109`, `test_repair_counts_root_and_future_and_respects_change_limit:118`, `test_default_balanced_cascade_preserves_quota_and_improves_ledger_if_using_extra_cells:132`, `test_window_expands_through_two_following_months:153`.

## `tests/test_checkpoint.py`

See public functions and callers below.

- Imports: `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.LENGTHS`, `core.engine.checkpoint.active_vector`, `core.engine.checkpoint.checkpoint_path`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.prefix_length`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.reusable_prefix`, `core.engine.checkpoint.write_checkpoint`, `core.legacy.objective_resume`, `core.legacy.objective_resume.choose_on_tie`, `core.legacy.objective_resume.make_checkpoint`, `core.legacy.objective_resume.solve_quality47`, `core.legacy.objective_resume.validate_incumbent`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `json`, `ortools`, `pathlib`, `pathlib.Path`, `tempfile`, `tempfile.TemporaryDirectory`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `setUp:16`, `test_roundtrip:22`, `test_replace:26`, `test_corrupt:29`, `test_scenario_isolation:32`, `test_pref_only:36`, `test_changed_hard:39`, `test_changed_source:42`, `test_same_input:45`, `test_score_mismatch:46`, `test_prefix:47`, `test_priority:48`, `test_fixed_model_valid_and_invalid:59`, `test_tie_preserves_best:69`, `test_resume_proven_prefix_and_changed_preferences:76`.

## `tests/test_clean_release.py`

Regression tests on the exact uploaded 4.7.5 checkpoint, independent of live inputs.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Request`, `core.engine.checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.reusable_prefix`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.migrate_checkpoint`, `core.engine.engine_checkpoint.model_builder_matches`, `core.engine.engine_config`, `core.engine.engine_config.KEYS`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.objectives.preference_checks.load_preferences`, `core.reporting.schedule_report`, `core.reporting.schedule_report.collect_report`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.replace`, `pathlib`, `pathlib.Path`, `shutil`, `tempfile`, `tempfile.TemporaryDirectory`, `types`, `types.SimpleNamespace`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:23`, `test_actual_checkpoint_and_scores:28`, `test_change_hard_data_invalidates_proof:44`, `test_change_soft_data_preserves_base_migration:52`, `test_nested_source_change_blocks_migration:60`, `test_no_old_cli:74`.

## `tests/test_continuity.py`

See public functions and callers below.

- Imports: `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_previous_day_continuity`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.constraints.hard_constraints.disable_admin_for_trial`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `setUp:18`, `apply_base:36`, `apply_rules:41`, `fix_shift:45`, `fix_first_day:49`, `assert_infeasible:54`, `assert_feasible:59`, `test_valid_month_including_boundary:65`, `test_first_day_non_shift_history_not_counted:75`, `test_first_day_no_prior_staff:81`, `test_second_day_disjoint:87`, `test_cross_shift_is_allowed:93`, `test_configurable_minimum:100`, `test_missing_history_rejected:106`, `test_invalid_minimum_rejected:111`, `test_disjoint_allowed_without_A07:116`.

## `tests/test_credits.py`

See public functions and callers below.

- Imports: `core.constraints.credit_constraints`, `core.constraints.credit_constraints.add_credit_objective`, `core.constraints.credit_constraints.add_demand_constraints`, `core.constraints.credit_constraints.add_request_constraints`, `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_consecutive_shift_constraints`, `core.constraints.hard_constraints.add_previous_day_continuity`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_shift_transition_constraints`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.constraints.hard_constraints.disable_admin_for_trial`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.credit_checks`, `core.validation.credit_checks.check_credits`, `core.validation.credit_checks.check_staffing`, `core.validation.credit_checks.check_work_credit`, `core.validation.credit_checks.demand_requirements`, `core.validation.credit_checks.request_map`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `fixture:21`, `test_default_demand_not_preferred:31`, `test_custom_demand:34`, `test_invalid_demand:39`, `test_daily_outside_month:44`, `test_credit_and_requests:49`, `test_fixed_and_nonshift_violations:58`, `test_duplicate_request:63`, `test_T_not_allowed:67`, `test_excess:71`, `test_invalid_credit_mapping:78`, `test_fixed_requests:85`, `test_forbidden_request:91`, `test_fixed_shift_must_hold:96`, `test_admin_fixed_shift_blocked:101`, `test_demand_and_objective:106`, `test_integration_sample:126`.

## `tests/test_day_balance.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_lower_bound`, `core.objectives.day_balance_checks.day_score`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_checks.e01_lower_bound`, `core.objectives.day_balance_constraints`, `core.objectives.day_balance_constraints.add_day_balance`, `core.optimization.objective_days`, `core.optimization.objective_days.refine_bounded`, `core.optimization.objective_days.solve_quality43`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `unittest`, `unittest.mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: `add`, `maximize`.
- Functions: `fixture:11`, `demand_for:16`, `test_calendar:19`, `test_overlap:23`, `test_count_shift_only_and_admin_excluded:26`, `test_weekend_bound:33`, `test_holiday_bound_no_admin:36`, `test_holiday_admin_variable_total:41`, `test_no_days:47`, `test_e01_sample:49`, `test_e01_mixed_rights_and_ct:54`, `test_e01_choose_high_person:59`, `test_e01_wide_spread_safe:64`, `test_holiday_priority_and_weekend_improve:69`, `test_skip_still_locks:87`, `test_timeout_fallback:98`, `test_integration_sample_holidays:110`, `sh:81`, `sw:82`.

## `tests/test_day_balance_v2.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_checks.day_sets`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.add_day_balance_v2`, `core.objectives.day_balance_v2.day_bound`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.day_balance_v2.distribution_score`, `core.optimization.objective_day_v2`, `core.optimization.objective_day_v2.refine_day`, `core.optimization.objective_days_v2`, `core.optimization.objective_days_v2.solve_quality431`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `importlib.util`, `importlib.util.find_spec`, `itertools`, `itertools.product`, `pathlib`, `pathlib.Path`, `unittest`, `unittest.mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: `add`, `maximize`.
- Functions: `fixture:13`, `demand:18`, `test_sample_consecutive:21`, `test_old_and_new:25`, `test_nonconsecutive:28`, `test_weekend:31`, `test_overlap_holiday_weekend:34`, `test_variable_admin:38`, `test_admin_allowed_but_not_used:41`, `test_no_days:44`, `test_single:45`, `test_support_relaxation_exhaustive:47`, `make:59`, `test_trial_and_lock:74`, `test_infeasible_trial_no_leak:81`, `test_timeout_keeps_incumbent:86`, `test_integration:94`.

## `tests/test_direct_swap.py`

See public functions and callers below.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `datetime`, `datetime.date`, `sqlalchemy`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.DBCase`.
- Callers: .
- Direct model references: `BusinessSchedule`, `SwapLog`.
- Functions: `prepare:13`, `test_direct_changes_do_not_require_manual_identity_reason_or_consent:20`, `test_direct_edit_still_rejects_six_consecutive_shifts_with_correct_staffing:39`.

## `tests/test_effective_inputs.py`

Hand-count date-effective ledgers and verify independent CP expressions.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_model.physical_previous`, `autoshift5.cascade_service`, `autoshift5.cascade_service.confirm_cascade`, `autoshift5.domain`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.month_record`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.EmployeeInput`, `autoshift5.schemas.JobInput`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `autoshift5.year_balance_cp`, `autoshift5.year_balance_cp.add_terms`, `autoshift5.year_metrics`, `autoshift5.year_metrics.YearMetrics`, `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.model.model_builder`, `core.model.model_builder.build_model`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `sqlalchemy`, `sqlalchemy.delete`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `validator.quality`, `validator.quality.validate_quality`.
- Callers: .
- Direct model references: `AnnualPlan`, `BusinessSchedule`, `InputSnapshot`, `Permission`, `PlanningMonth`, `ScheduleVersion`.
- Functions: `test_monthly_permission_edit_replaces_partial_grants_and_preserves_other_months:28`, `test_dated_relational_permissions_are_shared_by_solver_and_validator:44`, `test_staff_override_retains_precedence_over_relational_envelope:63`, `test_partial_shift_month_counts_and_cp_vector_match_by_hand:71`, `test_admin_becoming_shift_is_included_only_for_participating_days:89`, `test_hard_tail_uses_five_v2_days_and_preserves_sixth_v1_day:97`, `test_year_balance_without_overtime_keeps_v1_ledger_and_v2_boundary:105`.

## `tests/test_engine.py`

See public functions and callers below.

- Imports: `ast`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.engine.autoshift_engine`, `core.engine.autoshift_engine.run_schedule`, `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.LAYERS`, `core.engine.checkpoint.LENGTHS`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.fingerprints_from_sources`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.reusable_prefix`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.UNIFIED_CORE`, `core.engine.engine_checkpoint.choose_checkpoint`, `core.engine.engine_checkpoint.historical_fingerprints`, `core.engine.engine_checkpoint.migrate_checkpoint`, `core.engine.engine_checkpoint.model_builder_matches`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `core.engine.engine_config.KEYS`, `core.engine.engine_config.STAGES`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.objectives.day_balance_checks`, `core.objectives.day_balance_checks.day_balance_rows`, `core.objectives.day_balance_v2`, `core.objectives.day_balance_v2.day_score_v2`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.flexible_rows`, `core.objectives.flexible_rotation.flexible_score`, `core.objectives.night_checks`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.objectives.preference_checks.preference_rows`, `core.objectives.preference_checks.preference_score`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.quality_checks.workforce_score`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.reporting.schedule_report`, `core.reporting.schedule_report.collect_report`, `core.reporting.schedule_report.print_report`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `json`, `pathlib`, `pathlib.Path`, `run_autoshift`, `run_autoshift.build_parser`, `run_autoshift.options_from_args`, `shutil`, `tempfile`, `tempfile.TemporaryDirectory`, `tests.reference_stage3`, `tests.reference_stage3.build_stage3`, `types`, `types.SimpleNamespace`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `sample_data:97`, `fixture:105`, `test_stage_order_and_budget:34`, `test_modes:38`, `test_options_validation:42`, `test_cli_params:45`, `test_builder_unchanged:48`, `setUp:54`, `cp:60`, `test_exact_historical_hash:62`, `test_migrate_three_versions:69`, `test_preferences_changed:73`, `test_hard_changed_no_proof:77`, `test_modified_new_engine_no_migration:81`, `test_modified_old_source_no_migration:84`, `test_priority_protection:87`, `test_retain_proof_on_equal:93`, `slot:110`, `test_full_report:122`, `test_reject_invalid_schedule:128`, `test_reject_wrong_score:131`, `test_model_parity:137`, `test_resume_and_changed_preferences:143`, `builder:49`.

## `tests/test_flexible49.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.reusable_prefix`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.historical_fingerprints`, `core.engine.engine_checkpoint.migrate_checkpoint`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.flexible_rotation`, `core.objectives.flexible_rotation.add_flexible_rotation`, `core.objectives.flexible_rotation.flexible_rows`, `core.objectives.flexible_rotation.flexible_score`, `core.objectives.flexible_rotation.flexible_targets`, `core.objectives.flexible_rotation.known_windows`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `core.reporting.excel_report`, `core.reporting.excel_report.write_full_report`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `openpyxl`, `openpyxl.load_workbook`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `pathlib`, `pathlib.Path`, `tempfile`, `tempfile.TemporaryDirectory`, `test_rest_balance`, `test_rest_balance.fixture`, `unittest`, `validator`, `validator.checkpoint_cells`, `validator.read_schedule`, `validator.score_vector`, `validator.validate_quality`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:20`, `blank:24`, `point:26`, `test_forward_good:30`, `test_reverse_short_first:32`, `test_streak:33`, `test_across_off:35`, `test_history:37`, `test_single_type_exempt:40`, `test_actual_scores_independent:44`, `test_targets:47`, `test_migrate_56_revoke_e05_e06:52`, `test_window_missing_boundary:58`, `test_excel_roundtrip_and_blank:60`, `test_cp_sat_exact_score:68`.

## `tests/test_input.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.employee_credit`, `core.data.calendar_utils.previous_days`, `core.data.calendar_utils.standard_credit`, `core.data.data_loader`, `core.data.data_loader.basic_warnings`, `core.data.data_loader.load_data`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `pathlib`, `pathlib.Path`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:12`, `test_groups:14`, `test_credit:18`, `test_credit_codes:22`, `test_history:26`, `test_warning:29`.

## `tests/test_input_dependencies.py`

Dependency validity is distinct from concurrent-write CAS.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.db`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.input_dependencies`, `autoshift5.input_dependencies.assert_current`, `autoshift5.input_dependencies.assert_versions_current`, `autoshift5.input_dependencies.capture`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.JobInput`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `datetime`, `datetime.date`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `types`, `types.SimpleNamespace`.
- Callers: .
- Direct model references: `BusinessSchedule`, `Holiday`, `InputSnapshot`, `OperationalAssignment`, `PlanningMonth`, `ScheduleLock`, `ScheduleVersion`.
- Functions: `draft:17`, `test_unrelated_year_change_does_not_block_approval:24`, `test_local_lock_change_invalidates_and_rolls_back_approval:33`, `test_queued_repair_survives_unrelated_change_but_cas_remains:43`, `test_year_dependencies_include_future_inputs:55`, `test_physical_neighbor_changes_invalidate_but_distant_v2_is_not_ledger:62`, `test_old_snapshot_without_dependency_proof_uses_conservative_guard:72`, `test_annual_member_requires_atomic_plan_confirmation:83`, `get:79`.

## `tests/test_job_recovery.py`

Real worker exit, durable recovery and a locked SQLite write retry.

- Imports: `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.jobs`, `autoshift5.jobs.JobManager`, `autoshift5.models`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `sqlalchemy`, `sqlalchemy.func`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `time`, `time.monotonic`, `time.sleep`.
- Callers: .
- Direct model references: `PlanningMonth`, `Request`, `RequestRevision`, `ScheduleVersion`, `SolverRun`.
- Functions: `test_abrupt_owned_worker_exit_is_failed_without_partial_schedule:15`, `test_restart_interrupts_unfinished_job_and_preserves_current_version:33`, `test_locked_database_fails_cleanly_then_same_request_can_be_retried:45`.

## `tests/test_lns.py`

See public functions and callers below.

- Imports: `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.engine.checkpoint`, `core.engine.checkpoint.fingerprints`, `core.model.model_builder`, `core.model.model_builder.ScheduleModel`, `core.optimization.lns_neighborhood`, `core.optimization.lns_neighborhood.NEW_CORE`, `core.optimization.lns_neighborhood.Neighborhood`, `core.optimization.lns_neighborhood.choose_neighborhood`, `core.optimization.lns_neighborhood.legacy_fingerprints`, `core.optimization.lns_neighborhood.make_rng`, `core.optimization.lns_neighborhood.rotation_targets`, `core.optimization.objective_lns`, `core.optimization.objective_lns.clone_neighborhood`, `core.optimization.objective_lns.refine_lns`, `core.optimization.objective_night`, `core.optimization.objective_night.Layer`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `ortools`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `pathlib`, `pathlib.Path`, `random`, `tempfile`, `tempfile.TemporaryDirectory`, `test_transitions`, `test_transitions.fixture`, `unittest`, `unittest.mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: `add`, `new_bool_var`.
- Functions: `test_target_contains_focus:17`, `test_time_window:22`, `test_staff_neighborhood:26`, `test_widen:29`, `test_no_outside:32`, `test_single_and_empty:36`, `test_seed:39`, `test_rotation_boundary:44`, `test_legacy_exact_hash:48`, `test_legacy_hard_change:57`, `context:69`, `test_clone_freeze:77`, `test_lns_proven_bound_and_lock:85`, `test_local_infeasible_not_global_proof:94`, `fallback:101`.

## `tests/test_model_builder.py`

See public functions and callers below.

- Imports: `core.data.data_loader`, `core.data.data_loader.load_data`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:17`, `test_variable_counts:20`, `test_one_shift:25`, `test_two_shifts_forbidden:33`, `test_no_shift:44`.

## `tests/test_night_balance.py`

See public functions and callers below.

- Imports: `copy`, `copy.deepcopy`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.night_checks`, `core.objectives.night_checks.NightGroupRow`, `core.objectives.night_checks.night_groups`, `core.objectives.night_checks.night_lower_bound`, `core.objectives.night_checks.night_rows`, `core.objectives.night_checks.night_score`, `core.objectives.night_constraints`, `core.objectives.night_constraints.add_night_balance`, `core.objectives.quality_checks`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.quality_checks.workforce_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective_night`, `core.optimization.objective_night.refine`, `core.optimization.objective_night.solve_quality42`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `unittest`, `unittest.mock`, `unittest.mock.Mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: `add`, `minimize`, `new_bool_var`.
- Functions: `fixture:12`, `make_assignments:19`, `test_same_e01_different_e02:30`, `test_groups:40`, `test_sample_lower_bound:48`, `test_divisible_bound:52`, `test_multiple_groups_bound:55`, `test_zero_groups:59`, `test_group_scores:63`, `test_counts_only_night:67`, `test_e02_improves_same_e01:75`, `test_forced_imbalance_soft:93`, `test_no_groups:102`, `test_refine_timeout:110`, `test_integration_two_scenarios:121`.

## `tests/test_overtime.py`

Minute accounting, durable confirmation and real CP integration.

- Imports: `autoshift5`, `autoshift5.annual`, `autoshift5.annual.confirm_plan`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_service`, `autoshift5.cascade_service.confirm_cascade`, `autoshift5.domain`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.replan`, `autoshift5.replan.ReplanInput`, `autoshift5.replan.confirm`, `autoshift5.replan.enqueue`, `autoshift5.replan.frames_for`, `autoshift5.replan.manifest`, `autoshift5.replan_objectives`, `autoshift5.replan_objectives.ReplanObjective`, `autoshift5.replan_worker`, `autoshift5.replan_worker.objective_for`, `autoshift5.reporting`, `autoshift5.reporting.export_version`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.Revision`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `autoshift5.year_balance`, `autoshift5.year_balance.balance_year`, `autoshift5.year_metrics`, `autoshift5.year_metrics.YearMetrics`, `core.data.overtime`, `core.data.overtime.ConvertedBalance`, `core.data.overtime.DEFAULT_POLICY`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `openpyxl`, `openpyxl.load_workbook`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `sqlalchemy`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `types`, `types.SimpleNamespace`.
- Callers: .
- Direct model references: `AnnualPlan`, `BusinessSchedule`, `InputSnapshot`, `OvertimeRevision`, `PlanningMonth`, `ScheduleVersion`, `SolverRun`.
- Functions: `with_overtime:22`, `test_converted_year_windows_keep_global_change_cap_and_valid_seams:27`, `test_real_annual_generation_captures_policy_and_confirms_v0_atomically:39`, `test_balance_job_confirmation_keeps_v1_and_physical_v2_distinct:58`, `test_replan_overtime_only_runs_and_creates_revision_on_confirmation:95`, `test_fresh_month_uses_captured_annual_ledger_and_converted_refinement:112`, `test_late_confirmation_is_captured_by_next_february_job_only:126`, `test_year_balance_counts_january_manual_work_when_solving_february:144`, `test_replan_includes_annual_manual_minutes_and_cp_objective_matches:157`, `test_api_filters_confirmation_audit_export_and_late_entries:172`, `enable:187`, `task:189`, `test_exact_minutes_and_different_shift_types:193`, `test_custom_rates_and_denominator_are_input_values:202`, `test_month_export_uses_captured_minutes_not_live_edits:210`, `test_only_confirmed_captured_and_edit_revokes_credit_without_mutating_snapshot:225`, `test_year_cp_matches_integer_ledger_without_rounding_or_duplicate_entries:238`, `test_disabled_keeps_original_year_score:250`, `test_repair_no_new_request_can_gradually_reduce_duty_after_outside_work:257`, `test_v2_swaps_do_not_change_annual_credit:270`.

## `tests/test_preferences.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.preference_checks`, `core.objectives.preference_checks.HEADERS`, `core.objectives.preference_checks.Preference`, `core.objectives.preference_checks.demo_preferences`, `core.objectives.preference_checks.load_preferences`, `core.objectives.preference_checks.preference_lower`, `core.objectives.preference_checks.preference_rows`, `core.objectives.preference_checks.preference_score`, `core.objectives.preference_checks.satisfied`, `core.objectives.preference_checks.validate_preferences`, `core.objectives.preference_constraints`, `core.objectives.preference_constraints.add_preferences`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `importlib.util`, `importlib.util.find_spec`, `openpyxl`, `openpyxl.Workbook`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `pathlib`, `pathlib.Path`, `tempfile`, `tempfile.TemporaryDirectory`, `unittest`.
- Callers: .
- Direct model references: `add`, `minimize`.
- Functions: `fixture:14`, `test_semantics:22`, `test_hard_conflicts:26`, `test_admin_off_not_t:29`, `test_weighted:32`, `test_duplicate:35`, `test_invalid:38`, `test_optional_sheet:42`, `test_read_sheet:46`, `test_demo:51`, `test_model_score:56`, `test_lock_previous_score:65`.

## `tests/test_quality.py`

See public functions and callers below.

- Imports: `core.constraints.admin_constraints`, `core.constraints.admin_constraints.add_admin_constraints`, `core.constraints.admin_constraints.add_all_request_constraints`, `core.constraints.admin_constraints.add_workforce_objective`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.engine_model`, `core.model.engine_model.build_stage3`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.quality_checks`, `core.objectives.quality_checks.ShiftBalanceRow`, `core.objectives.quality_checks.shift_balance_rows`, `core.objectives.quality_checks.shift_balance_score`, `core.objectives.quality_checks.workforce_score`, `core.objectives.soft_constraints`, `core.objectives.soft_constraints.add_shift_balance`, `core.optimization.objective`, `core.optimization.objective.solve_shift_quality`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `core.validation.admin_checks`, `core.validation.admin_checks.AdminCreditRow`, `core.validation.admin_checks.check_admin_credits`, `core.validation.credit_checks`, `core.validation.credit_checks.check_staffing`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `unittest`, `unittest.mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: .
- Functions: `fixture:19`, `test_equal:28`, `test_unequal:31`, `test_only_allowed:34`, `test_one_or_no_allowed:37`, `test_lex_score:41`, `test_only_shift_not_admin:46`, `test_workforce_score:53`, `test_workforce_no_admin:60`, `test_exact_balance:67`, `test_unavoidable_gap_is_soft:79`, `small_model:87`, `test_priority_no_extra_admin:95`, `test_disabled:102`, `test_timeout_fallback:107`, `test_sample_both_scenarios:116`, `row:54`.

## `tests/test_read_views.py`

Historical reads, live overlays, batch accounting and HTTP artifact lifetime.

- Imports: `autoshift5`, `autoshift5.admin_support`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.domain`, `autoshift5.domain.deserialize`, `autoshift5.domain.serialize`, `autoshift5.models`, `autoshift5.overtime`, `autoshift5.overtime.annual_report`, `autoshift5.reporting`, `autoshift5.reporting.export_version`, `autoshift5.repository`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `io`, `io.BytesIO`, `openpyxl`, `openpyxl.load_workbook`, `sqlalchemy`, `sqlalchemy.event`, `tests.test_admin_support`, `tests.test_admin_support.admin_fixture`, `tests.test_v50`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`, `unittest.mock`, `unittest.mock.patch`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: `BusinessSchedule`, `PlanningMonth`, `Preference`, `Request`.
- Functions: `test_monthly_weekend_metrics_keep_imported_history_without_previous_plan:23`, `test_annual_comparison_does_not_group_partial_shift_participation_with_full_month:34`, `test_invalid_current_inputs_do_not_prevent_historical_calendar_or_export:46`, `test_historical_business_exports_do_not_overlay_revoked_admin_rights:64`, `test_year_metrics_are_explicitly_lazy_and_not_filled_with_zero:87`, `test_annual_credit_queries_do_not_grow_with_number_of_months:97`, `measured:99`, `record:101`.

## `tests/test_refactor_architecture.py`

Dependency direction and provenance invalidation, not file-count assertions.

- Imports: `autoshift5`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.provenance`, `hashlib`, `pathlib`, `pathlib.Path`, `scripts.audit_project`, `scripts.audit_project.module_graph`, `tempfile`, `tempfile.TemporaryDirectory`, `unittest`, `unittest.mock`, `unittest.mock.patch`.
- Callers: .
- Direct model references: .
- Functions: `test_application_dependencies_have_no_cycles_including_lazy_imports:13`, `test_source_cache_reuses_hashes_and_invalidates_when_source_changes:20`.

## `tests/test_refactor_database.py`

Canonical pointers, read-only GET, historical migration and relational guards.

- Imports: `alembic`, `alembic.command`, `alembic.config`, `alembic.config.Config`, `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.migration_service`, `autoshift5.migration_service.inventory`, `autoshift5.migration_service.upgrade_database`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.snapshot`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `contextlib`, `contextlib.closing`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.func`, `sqlalchemy.select`, `sqlite3`, `tests.test_v50`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`.
- Callers: .
- Direct model references: `BusinessSchedule`, `PlanningMonth`.
- Functions: `test_all_business_gets_leave_empty_lifecycle_and_revision_unchanged:23`, `test_v0_property_is_derived_and_cannot_be_assigned:32`, `test_cross_month_references_rejected_in_database:39`, `legacy:48`, `test_upgrade_with_official_v1_v2_keeps_every_legacy_row:59`, `test_conflicting_legacy_v0_refuses_upgrade_and_preserves_schema:73`, `test_historical_first_migration_is_frozen_and_upgrade_is_repeatable:83`.

## `tests/test_repair_balance.py`

Real bounded-repair refinement and independent workload/guard checks.

- Imports: `autoshift5`, `autoshift5.cascade`, `autoshift5.cascade.inspect_candidate`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_service`, `autoshift5.cascade_service.confirm_cascade`, `autoshift5.domain`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair_balance`, `autoshift5.repair_balance.Workload`, `autoshift5.repair_balance.balanced_proof`, `autoshift5.repair_balance.refine_repair`, `autoshift5.repair_balance_context`, `autoshift5.repair_balance_context.month_record`, `autoshift5.schemas`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.RequestBatch`, `autoshift5.worker`, `autoshift5.worker.execute`, `copy`, `copy.deepcopy`, `core.data.models`, `core.data.models.Request`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `sqlalchemy`, `sqlalchemy.select`, `test_v50`, `test_v50.ASOF`, `test_v50.DBCase`, `test_v50.fixture`, `test_v50.seed_month`, `time`, `time.perf_counter`.
- Callers: .
- Direct model references: `PlanningMonth`.
- Functions: `example:22`, `test_cp_matches_independent_annual_monthly_and_night_metrics:29`, `test_real_refinement_improves_load_without_more_short_rest_or_resources:41`, `test_cp_workload_totals_follow_new_demand_instead_of_old_baseline:53`, `test_max_changes_and_locked_cells_remain_hard_limits:66`, `test_no_change_expired_budget_and_cancel_keep_validated_fallback:73`, `test_outside_year_counts_are_fixed_and_missing_months_not_invented:82`, `test_extra_change_proof_retains_base_certificate_without_false_r1_claim:94`, `test_unsupported_frontier_hours_keep_the_stable_repair:105`, `prepare:114`, `test_local_worker_records_context_summary_and_leaves_live_baseline:122`, `test_linked_worker_confirms_atomically:134`, `test_changed_inputs_in_a_context_month_block_stale_confirmation:144`, `test_disabled_balance_preserves_old_pipeline:154`.

## `tests/test_repair_reference.py`

A migrated applied schedule is a reference, not an inferred V1 approval.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business.lifecycle`, `autoshift5.business.repair_reference`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair.repair_schedule`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.RequestBatch`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `core.data.models`, `core.data.models.Request`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `sqlalchemy`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`.
- Callers: .
- Direct model references: `BusinessSchedule`, `PlanningMonth`, `Request`, `SolverRun`.
- Functions: `prepare_legacy:18`, `test_default_legacy_reference_keeps_elapsed_applied_cells_without_approving_v1:32`, `test_explicit_old_v0_cannot_rewrite_elapsed_applied_assignments:43`, `test_frozen_request_conflict_names_the_employee_date_and_codes:50`.

## `tests/test_replan.py`

REPLAN integration on isolated SQLite, independent checks and real linked CP.

- Imports: `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Swap`, `autoshift5.db`, `autoshift5.db.bump`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.replan`, `autoshift5.replan.ReplanInput`, `autoshift5.replan.StaffChange`, `autoshift5.replan.confirm`, `autoshift5.replan.enqueue`, `autoshift5.replan.frames_for`, `autoshift5.replan.manifest`, `autoshift5.replan.result_codes`, `autoshift5.replan_worker`, `autoshift5.replan_worker.inspect`, `autoshift5.replan_worker.objective_for`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.Revision`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.historical_fingerprints`, `core.engine.engine_checkpoint.migrate_checkpoint`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.func`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `tests.test_v50.seed_month`.
- Callers: .
- Direct model references: `AnnualPlan`, `AnnualRevision`, `BusinessSchedule`, `Employee`, `Holiday`, `PlanningMonth`, `RuleProfile`, `SolverRun`.
- Functions: `test_monthly_repair_after_replan_accepts_added_roster_and_compares_versions:19`, `test_insufficient_staff_and_demand_change:37`, `test_staff_changes_revoke_legacy_checkpoint_proofs:49`, `test_v1_ledger_and_v2_tail_have_separate_sources:58`, `test_confirmation_failure_rolls_back_entire_revision_and_all_pointers:87`, `test_shift_to_admin_keeps_admin_policy_and_standard_credit:100`, `seed_plan:118`, `run_replan:126`, `test_remove_shift_trial_confirm_preserves_old_v0_and_creates_atomic_manifest:131`, `test_add_shift_midmonth_has_explicit_history_and_can_apply_then_replan_again:153`, `test_leader_loss_is_enforced_independently_and_infeasible_does_not_change_plan:169`, `test_stale_trial_rejected_and_no_official_revision_created:178`, `test_approved_v1_v2_stay_unchanged_when_replanning_same_month:192`, `test_preview_and_history_api_are_read_only:209`.

## `tests/test_rest_balance.py`

See public functions and callers below.

- Imports: `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_rows`, `core.objectives.rest_checks.rest_scores`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rest_checks.weekend_lower`, `core.objectives.rest_constraints`, `core.objectives.rest_constraints.add_rest_balance`, `core.optimization.solver`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `fixture:11`, `test_isolated_vs_pair:25`, `test_non_shift_not_rest:30`, `test_night_monday:34`, `test_history_block:40`, `test_long_extra:43`, `test_last_day_not_invented:47`, `test_month_ends_sunday:50`, `test_sunday_first:54`, `test_holiday_weekend_still_rest_weekend:57`, `test_bound:61`, `test_scores:64`, `test_model_terms_match_independent:70`, `test_prefers_pair:82`, `test_full_weekend_avoids_monday_night:93`.

## `tests/test_rotation.py`

See public functions and callers below.

- Imports: `core.data.models`, `core.data.models.Employee`, `core.data.models.Request`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.objectives.rest_bound_v2`, `core.objectives.rest_bound_v2.min_touched`, `core.objectives.rest_bound_v2.weekend_lower_v2`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.objectives.rotation_checks.rotation_rows`, `core.objectives.rotation_checks.rotation_score`, `core.objectives.rotation_constraints`, `core.objectives.rotation_constraints.add_rotation_balance`, `core.optimization.objective_lex_v2`, `core.optimization.objective_lex_v2.refine_lex`, `core.optimization.solver`, `core.optimization.solver.SolveResult`, `core.optimization.solver.solve`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `itertools`, `itertools.product`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `test_rest_balance`, `test_rest_balance.fixture`, `types`, `types.SimpleNamespace`, `unittest`.
- Callers: .
- Direct model references: `add`, `new_int_var`.
- Functions: `blank:16`, `test_same_type:21`, `test_change_and_short:24`, `test_off_breaks_pair:28`, `test_ct_breaks_pair:31`, `test_history:35`, `test_threshold_equal_not_short:38`, `test_invalid_threshold:42`, `test_admin_excluded:45`, `test_balance_gap:50`, `sample:57`, `test_normal:61`, `test_holiday:64`, `test_disabled:67`, `test_incomplete_weekend:70`, `test_dp_exhaustive:74`, `test_model_matches_score:87`, `test_prefers_same:97`, `test_lex_bound_not_componentwise:105`, `test_trial_infeasible_next_integer:117`.

## `tests/test_sequences.py`

See public functions and callers below.

- Imports: `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_consecutive_shift_constraints`, `core.constraints.hard_constraints.add_previous_day_continuity`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.constraints.hard_constraints.disable_admin_for_trial`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.sequence_checks`, `core.validation.sequence_checks.check_sequences`, `core.validation.sequence_checks.history_codes`, `core.validation.sequence_checks.sequence_limits`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `fixture:16`, `check:30`, `test_night_violation_at_boundary:35`, `test_work_violation_at_boundary:40`, `test_non_shift_codes_break_streak:45`, `test_historical_violation_not_rejected_when_new_day_off:52`, `test_missing_history:56`, `test_invalid_limit:62`, `solve_fixed:71`, `test_three_nights_allowed:83`, `test_four_nights_forbidden:86`, `test_five_shift_days_allowed:89`, `test_six_shift_days_forbidden:92`, `test_boundary_nights:95`, `test_boundary_work:98`, `test_boundary_non_shift_breaks_streak:101`, `test_configurable_limits:106`, `test_missing_history:110`, `test_full_month_with_group_A:117`.

## `tests/test_staffing.py`

See public functions and callers below.

- Imports: `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_shift_eligibility`, `core.constraints.hard_constraints.add_staffing_constraints`, `core.constraints.hard_constraints.disable_admin_for_trial`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `importlib.util`, `importlib.util.find_spec`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `setUp:16`, `apply_rules:29`, `assert_infeasible:35`, `test_valid_month:40`, `test_understaffed:53`, `test_overstaffed:60`, `test_no_leader:66`, `test_ineligible_shift:73`, `test_admin_disabled_for_trial:78`, `test_configurable_limits:83`, `test_invalid_limits:92`.

## `tests/test_transitions.py`

See public functions and callers below.

- Imports: `core.constraints.hard_constraints`, `core.constraints.hard_constraints.add_shift_transition_constraints`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.model.model_builder`, `core.model.model_builder.build_model`, `core.optimization.solver`, `core.optimization.solver.solve`, `core.validation.transition_checks`, `core.validation.transition_checks.check_transitions`, `core.validation.transition_checks.forbidden_pairs`, `core.validation.transition_checks.gap_minutes`, `core.validation.transition_checks.transition_config`, `datetime`, `datetime.date`, `datetime.timedelta`, `importlib.util`, `importlib.util.find_spec`, `unittest`.
- Callers: .
- Direct model references: .
- Functions: `fixture:14`, `check:28`, `test_matrix:33`, `test_12_hours:38`, `test_explicit_independent_of_hours:41`, `test_boundary_rejected:44`, `test_exact_min_allowed:49`, `test_off_between:54`, `test_no_two_shifts:59`, `test_missing_history:62`, `test_missing_config:68`, `test_bad_clock_or_offset:74`, `test_alternative_midnight_schedule:82`, `test_history_across_day_off_when_needed:87`, `solve_fixed:102`, `test_b02:110`, `test_boundary:113`, `test_8_hours_allowed:116`, `test_12_hours_forbidden:119`, `test_off_allowed:122`, `test_two_day_gap:125`.

## `tests/test_v1_publications.py`

See public functions and callers below.

- Imports: `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.publications`, `autoshift5.publications.latest`, `autoshift5.publications.publish`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.RequestBatch`, `autoshift5.schemas.Revision`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `sqlalchemy`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.func`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`.
- Callers: .
- Direct model references: `BusinessSchedule`, `ScheduleVersion`, `V1Publication`.
- Functions: `prepare:17`, `test_publish_then_repair_and_republish_before_finalizing:24`, `test_publication_api_shows_frozen_published_reference_without_creating_v2:59`.

## `tests/test_v1_reopening.py`

Real SQLite recovery, solver, replacement and rollback; never the live database.

- Imports: `autoshift5`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.business_api.Reopen`, `autoshift5.business_api.Swap`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.publications`, `autoshift5.publications.publish`, `autoshift5.reopening`, `autoshift5.reopening.preview`, `autoshift5.reopening.reopen`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.snapshot`, `autoshift5.schedule_sources`, `autoshift5.schedule_sources.current_recovery`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.Revision`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `datetime`, `datetime.date`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `sqlalchemy`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.func`, `sqlalchemy.select`, `tests.test_v50`, `tests.test_v50.ASOF`, `tests.test_v50.DBCase`.
- Callers: .
- Direct model references: `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `ScheduleVersion`, `SwapLog`, `V1Publication`, `V1Reopen`.
- Functions: `prepare:21`, `swap_payload:32`, `test_preview_readonly_clone_official_v1_preserve_all_history_and_require_repair:37`, `test_real_repair_refinalization_resets_every_v2_cell_and_stays_idempotent:71`, `test_stale_confirmation_rejected_without_changes:96`, `test_database_protects_old_approval_and_archive:106`, `test_failure_rolls_back_reopening_clone_revision_and_official_pointer:117`, `test_api_archives_logs_and_blocks_v2_while_reopened:129`.

## `tests/test_v50.py`

5.0 regression and real CP-SAT integration; no mock Solver results.

- Imports: `autoshift5`, `autoshift5.annual`, `autoshift5.annual.annual_statistics`, `autoshift5.annual.confirm_plan`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.db`, `autoshift5.db.ROOT`, `autoshift5.db.backup`, `autoshift5.db.bump`, `autoshift5.db.initialize`, `autoshift5.db.make_engine`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.domain.Unsupported`, `autoshift5.domain.changed_cells`, `autoshift5.domain.deserialize`, `autoshift5.domain.history_gaps`, `autoshift5.domain.serialize`, `autoshift5.importer`, `autoshift5.importer.import_legacy`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.repair.repair_schedule`, `autoshift5.reporting`, `autoshift5.reporting.export_version`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.CellEdit`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.DraftEdit`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.LockInput`, `autoshift5.schemas.RequestBatch`, `autoshift5.schemas.RequestTransition`, `autoshift5.services`, `autoshift5.services.Service`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.repair_metrics`, `autoshift5.validation.validate_month`, `autoshift5.validation.validate_repair`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `copy`, `copy.deepcopy`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.data.models`, `core.data.models.Employee`, `core.data.models.MonthData`, `core.data.models.Request`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `core.validation.credit_checks`, `core.validation.credit_checks.demand_requirements`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.timedelta`, `datetime.timezone`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `hashlib`, `hashlib.sha256`, `json`, `openpyxl`, `openpyxl.load_workbook`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.exc`, `sqlalchemy.exc.IntegrityError`, `sqlalchemy.func`, `sqlalchemy.orm`, `sqlalchemy.orm.sessionmaker`, `sqlalchemy.select`, `sqlalchemy.text`, `sqlalchemy.update`, `tempfile`, `tempfile.TemporaryDirectory`, `unittest`, `uuid`, `uuid.uuid4`, `validator.excel_schedule`, `validator.excel_schedule.read_schedule`, `validator.quality`, `validator.quality.score_vector`.
- Callers: `scripts.benchmark_annual`, `scripts.benchmark_business`, `scripts.benchmark_refactor`, `scripts.benchmark_replan`, `scripts.seed_admin_support_e2e`, `scripts.seed_business_e2e`, `scripts.seed_replan_e2e`, `tests.test_admin_support`, `tests.test_business_lifecycle`, `tests.test_direct_swap`, `tests.test_effective_inputs`, `tests.test_input_dependencies`, `tests.test_job_recovery`, `tests.test_overtime`, `tests.test_read_views`, `tests.test_refactor_database`, `tests.test_repair_reference`, `tests.test_replan`, `tests.test_v1_publications`, `tests.test_v1_reopening`, `tests.test_work_time_toggle`.
- Direct model references: `AnnualPlan`, `Assignment`, `Demand`, `Employee`, `HistoricalAssignment`, `InputSnapshot`, `MonthlySetting`, `Permission`, `PlanningMonth`, `Request`, `RuleProfile`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`.
- Functions: `fixture:43`, `seed_month:60`, `code:52`, `setUp:87`, `seed:92`, `test_fresh_boundary_conflict_is_not_stale_real_solver:98`, `test_legacy_boundary_status_is_normalized_without_mutation:114`, `test_sqlite_settings_and_foreign_keys:123`, `test_dry_run_and_equivalence:130`, `test_import_idempotent:135`, `test_import_unknown_sheet_rolls_back:141`, `test_import_conflicting_request_rejected:147`, `test_source_files_unchanged:153`, `test_full_codes_are_immutable_at_database_level:160`, `test_snapshot_roundtrip:167`, `test_request_overlay_preserves_schedule:171`, `test_conflict_and_explicit_replacement:180`, `test_request_cancellation_revision:188`, `test_bulk_cross_month_and_rollback:194`, `test_optimistic_lock:200`, `test_backup_has_wal_data:205`, `test_jobs_do_not_conflict:212`, `test_stale_job_rejected_before_persistence:217`, `test_cancelled_job_no_version:229`, `test_db_fresh_and_resume_real_solver:235`, `test_fresh_rebuild_existing_month_with_new_ct_bkd_real_solver:245`, `test_resume_with_pending_requests_still_requires_repair:270`, `test_repair_review_confirm_and_export_real_solver:276`, `test_confirm_stale_pointer_rejected:294`, `test_admin_t_to_shift_and_no_admin_increase:302`, `test_two_people_swap_real_solver:319`, `test_no_new_request_no_changes:329`, `test_special_codes_and_one_cell_accounting:333`, `test_shift_to_shift_counts_one_cell:343`, `test_small_r1_optimum_and_cell_limit:349`, `test_locks_past_and_night_started:359`, `test_outside_scope_rejected:366`, `test_unknown_is_not_infeasible:371`, `test_validator_rejects_wrong_score:376`, `test_validator_rejects_hard_violation:381`, `test_cancellation_is_distinct:385`, `test_boundary_detects_violation:390`, `test_missing_history_never_filled_off:398`, `test_failure_in_second_month_saves_no_partial_versions:405`, `test_real_solver_twelve_month_leap_year_and_atomic_v0:419`, `test_cross_month_repair_fails_closed:448`, `test_staffing_schema_rejects_missing_fields:459`, `test_validation_hours_are_explicit_and_versioned:465`, `test_api_validation_overlay_and_docs:477`, `test_cross_origin_writes_rejected:490`.

## `tests/test_validator51.py`

See public functions and callers below.

- Imports: `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.read_checkpoint`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.migrate_checkpoint`, `core.engine.engine_checkpoint.model_builder_matches`, `core.engine.engine_config`, `core.engine.engine_config.STAGES`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.timedelta`, `json`, `pathlib`, `pathlib.Path`, `unittest`, `validator`, `validator.BY_ID`, `validator.Finding`, `validator.Kind`, `validator.RULES`, `validator.RuleResult`, `validator.Severity`, `validator.Status`, `validator.checkpoint_cells`, `validator.validate_structure`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:17`, `report:21`, `test_registry_unique:23`, `test_registry_sources_exist:24`, `test_objective_order_and_flags:27`, `test_actual_grid:30`, `test_actual_training:36`, `test_missing:38`, `test_duplicate:39`, `test_unknown_id:40`, `test_blank:42`, `test_bad_type:44`, `test_mapping:46`, `test_missing_history:47`, `test_conflicting_training_not_silently_changed:50`, `test_hard_fail_needs_error:53`, `test_soft_not_error:55`, `test_source_hash_unchanged:57`, `test_json_report:62`.

## `tests/test_validator52.py`

See public functions and callers below.

- Imports: `copy`, `copy.deepcopy`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.read_checkpoint`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.objectives.preference_checks.load_preferences`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `pathlib`, `pathlib.Path`, `subprocess`, `sys`, `unittest`, `validator`, `validator.Status`, `validator.checkpoint_cells`, `validator.validate_hard_rules`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:15`, `report:21`, `rule:24`, `assert_fail:25`, `test_actual:26`, `test_staff_missing:30`, `test_empty_shift:33`, `test_excess:36`, `test_no_leader:39`, `test_duplicate_ca_training:43`, `test_eligibility:46`, `test_continuity_history:48`, `test_night:51`, `test_work_chain:53`, `test_cross_month_night:55`, `test_dt_breaks_sequence:59`, `test_training_conflict:62`, `test_wrong_nonshift:65`, `test_fixed_shift:66`, `test_unrequested_training:67`, `test_shift_t:68`, `test_admin_weekend:69`, `test_admin_off_weekday:70`, `test_admin_cap:71`, `test_admin_disabled:74`, `test_daily_override:77`, `test_missing_history:81`, `test_invalid_config:85`, `test_invalid_preferences:89`, `test_missing_cell:90`, `test_generator:93`, `test_no_solver_import:94`.

## `tests/test_validator53.py`

See public functions and callers below.

- Imports: `copy`, `copy.deepcopy`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.read_checkpoint`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `pathlib`, `pathlib.Path`, `subprocess`, `sys`, `unittest`, `validator`, `validator.Status`, `validator.checkpoint_cells`, `validator.validate_working_time`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:15`, `report:22`, `rule:25`, `fs:26`, `policy:27`, `work:28`, `test_actual:29`, `test_forbidden_and_zero_rest:33`, `test_exact_eight_hours:36`, `test_consecutive_nights:39`, `test_boundary:42`, `test_past_only_not_flagged:46`, `test_missing_history_not_pass:50`, `test_known_error_even_missing_history:54`, `test_bad_grid_pending:58`, `test_training_before_night:61`, `test_training_after_evening:64`, `test_phi_overlap:67`, `test_phi_overlap_at_zero_min:70`, `test_phi_unknown_partial:74`, `test_full_phi_policy:77`, `test_invalid_policy:81`, `test_bad_override:83`, `test_override_actual_hours:86`, `test_night_and_training_same_day:90`, `test_no_solver:93`, `test_generator:97`, `test_phi_cross_month:99`, `test_rest_through_off_with_larger_threshold:103`, `test_user_data_not_mutated:108`.

## `tests/test_validator54.py`

See public functions and callers below.

- Imports: `copy`, `copy.deepcopy`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.source_hashes`, `core.objectives.preference_checks`, `core.objectives.preference_checks.Preference`, `core.objectives.preference_checks.load_preferences`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `json`, `pathlib`, `pathlib.Path`, `subprocess`, `sys`, `unittest`, `validator`, `validator.Status`, `validator.checkpoint_cells`, `validator.quality`, `validator.quality.OBJECTIVE_IDS`, `validator.score_vector`, `validator.validate_quality`, `validator.working_time`, `validator.working_time.parse_work_policy`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:16`, `run_report:23`, `rule:26`, `test_actual_vector:27`, `test_target:32`, `test_short_warning:34`, `test_preference_warning:37`, `test_preference_weight:40`, `test_no_preferences:43`, `test_actual_off_not_reconstructed:44`, `test_holiday_weekend_disjoint:48`, `test_missing_history:52`, `test_missing_grid:56`, `test_reference_mismatch:59`, `test_reference_invalid:63`, `test_disabled:65`, `test_bkd_rest:68`, `test_phi_optional:71`, `test_generator:75`, `test_no_solver_or_mutation:76`, `test_json:84`.

## `tests/test_validator55.py`

See public functions and callers below.

- Imports: `contextlib`, `contextlib.redirect_stdout`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.source_hashes`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `io`, `io.StringIO`, `json`, `openpyxl`, `openpyxl.load_workbook`, `pathlib`, `pathlib.Path`, `tempfile`, `tempfile.TemporaryDirectory`, `unittest`, `validator`, `validator.Status`, `validator.__main__`, `validator.__main__.main`, `validator.checkpoint_cells`, `validator.read_schedule`, `validator.score_vector`, `validator.validate_quality`, `validator.write_schedule`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:18`, `setUp:25`, `edit:29`, `report:34`, `rule:35`, `test_roundtrip:36`, `test_numeric_shift:39`, `test_blank:41`, `test_bad_code:43`, `test_formula:45`, `test_wrong_month:47`, `test_excel_date:49`, `test_duplicate_date:51`, `test_duplicate_employee:53`, `test_missing_employee:55`, `test_unknown_employee:57`, `test_group_mismatch:59`, `test_extra_column:61`, `test_training_not_reconstructed:63`, `test_staff_removed:67`, `test_no_overwrite:69`, `test_readonly:71`, `test_cli_json:73`, `test_cli_export:77`, `test_bad_sheet:81`, `test_source_hash_unchanged:83`.

## `tests/test_validator56.py`

See public functions and callers below.

- Imports: `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.autoshift_engine`, `core.engine.autoshift_engine.run_schedule`, `core.engine.checkpoint`, `core.engine.checkpoint.Checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.read_checkpoint`, `core.engine.checkpoint.reusable_prefix`, `core.engine.checkpoint.write_checkpoint`, `core.engine.engine_checkpoint`, `core.engine.engine_checkpoint.historical_fingerprints`, `core.engine.engine_checkpoint.migrate_checkpoint`, `core.engine.engine_config`, `core.engine.engine_config.EngineOptions`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `dataclasses`, `dataclasses.replace`, `importlib.util`, `importlib.util.find_spec`, `pathlib`, `pathlib.Path`, `run_autoshift`, `run_autoshift.build_parser`, `tempfile`, `tempfile.TemporaryDirectory`, `unittest`, `unittest.mock`, `unittest.mock.patch`, `validator.engine_gate`, `validator.engine_gate.ValidationRejected`, `validator.engine_gate.check_candidate`, `validator.engine_gate.validate_and_persist`, `validator.quality`, `validator.quality.score_vector`, `validator.result`, `validator.result.RuleResult`, `validator.result.Status`, `validator.structure`, `validator.structure.checkpoint_cells`.
- Callers: .
- Direct model references: .
- Functions: `setUpClass:22`, `setUp:30`, `persist:35`, `test_actual_gate:40`, `test_write_after_gate:47`, `test_keep_old_no_write:51`, `test_stateless_still_validated:54`, `test_mismatched_score_rejects:59`, `test_codes_mismatch_rejects:64`, `test_hard_violation_rejects:69`, `test_strict_rejects_missing_phi:75`, `test_explicit_policy_incomplete_rejects:79`, `test_exception_rejects:83`, `test_chosen_different_rejects:88`, `test_missing_other_rule_rejects:93`, `test_old_48_migration:101`, `test_changed_data_no_migration:106`, `test_cli_flags:111`, `test_engine_gate_before_write:116`.

## `tests/test_work_time_toggle.py`

See public functions and callers below.

- Imports: `autoshift5`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.business_api.Approval`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.deserialize`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.require`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.RequestBatch`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.validation_policy`, `autoshift5.validation_policy.set_work_time_enabled`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `core.data.models`, `core.data.models.Request`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `tests.test_v50`, `tests.test_v50.DBCase`, `tests.test_v50.fixture`, `validator.result`, `validator.result.Status`, `validator.working_time`, `validator.working_time.validate_working_time`.
- Callers: .
- Direct model references: `BusinessSchedule`, `InputSnapshot`, `PlanningMonth`, `ScheduleVersion`.
- Functions: `example:18`, `test_only_explicit_false_skips_nonshift_hours:22`, `test_pausing_nonshift_hours_keeps_shift_rest_and_transition_checks:31`, `test_policy_revalidation_preserves_assignments_and_supports_reenable:39`.

## `tests/test_year_balance.py`

Real annual exchanges/CP, independent metrics, frozen cells and atomic drafts.

- Imports: `autoshift5`, `autoshift5.annual`, `autoshift5.annual.annual_statistics`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.cascade_model`, `autoshift5.cascade_model.CascadeFrame`, `autoshift5.cascade_model.LinkedModel`, `autoshift5.cascade_model.previous_with`, `autoshift5.cascade_service`, `autoshift5.cascade_service.confirm_cascade`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.CODE_ID`, `autoshift5.domain.Conflict`, `autoshift5.models`, `autoshift5.repair`, `autoshift5.repair.RepairOptions`, `autoshift5.reporting`, `autoshift5.reporting.export_annual`, `autoshift5.repository`, `autoshift5.repository.codes_for`, `autoshift5.repository.load_month`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.ConfirmInput`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.LockInput`, `autoshift5.validation`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `autoshift5.year_balance`, `autoshift5.year_balance.ExchangeSearch`, `autoshift5.year_balance.balance_year`, `autoshift5.year_balance_cp`, `autoshift5.year_balance_cp.add_terms`, `autoshift5.year_balance_cp.refine_windows`, `autoshift5.year_metrics`, `autoshift5.year_metrics.YearMetrics`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.models`, `core.data.models.Employee`, `core.data.models.Request`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.timedelta`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `ortools.sat.python`, `ortools.sat.python.cp_model`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.select`, `test_v50`, `test_v50.ASOF`, `test_v50.DBCase`, `test_v50.fixture`, `test_v50.seed_month`, `time`, `time.perf_counter`.
- Callers: .
- Direct model references: `AnnualPlan`, `PlanningMonth`, `ScheduleVersion`.
- Functions: `frames_for:31`, `skewed_frames:40`, `test_reporting_and_export_include_admin_with_uniform_columns:60`, `test_full_weekend_crosses_month_and_monday_night:78`, `test_weighted_targets_distinguish_ct_and_contract_credit:88`, `test_incremental_ledger_and_cp_vector_match_independent_counts:99`, `test_cp_ties_never_replace_a_better_downstream_incumbent:118`, `test_unfixed_cp_window_really_improves_a_valid_baseline:127`, `test_real_search_improves_year_and_preserves_hard_rules:136`, `test_actual_published_locks_scope_and_zero_change_cap:146`, `test_cancelled_before_solving_has_no_candidate:158`, `seed_year:162`, `test_draft_atomic_api_confirm_keeps_v0_and_reports_year:171`, `test_stale_group_confirmation_rolls_back_every_month:192`, `test_atomic_balance_does_not_downgrade_published_first_month:200`.

## `tests/test_year_clear.py`

Year reset preserves inputs/history and permits a real fresh annual solve.

- Imports: `autoshift5`, `autoshift5.annual`, `autoshift5.annual.confirm_plan`, `autoshift5.api`, `autoshift5.api.create_app`, `autoshift5.db`, `autoshift5.db.revision`, `autoshift5.domain`, `autoshift5.domain.Conflict`, `autoshift5.domain.LOCAL_TZ`, `autoshift5.models`, `autoshift5.repository`, `autoshift5.repository.snapshot`, `autoshift5.schemas`, `autoshift5.schemas.JobInput`, `autoshift5.schemas.YearClearInput`, `autoshift5.validation`, `autoshift5.validation.boundary_report`, `autoshift5.validation.validate_month`, `autoshift5.version_service`, `autoshift5.version_service.save_version`, `autoshift5.worker`, `autoshift5.worker.execute`, `autoshift5.year_clear`, `autoshift5.year_clear.clear_year`, `autoshift5.year_clear.preview_clear`, `contextlib`, `contextlib.closing`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `fastapi.testclient`, `fastapi.testclient.TestClient`, `pathlib`, `pathlib.Path`, `sqlalchemy`, `sqlalchemy.select`, `sqlite3`, `test_v50`, `test_v50.ASOF`, `test_v50.DBCase`, `test_v50.fixture`, `test_v50.seed_month`, `unittest.mock`, `unittest.mock.patch`, `uuid`, `uuid.uuid4`.
- Callers: .
- Direct model references: `AnnualPlan`, `HistoricalAssignment`, `Holiday`, `InputSnapshot`, `PlanningMonth`, `Preference`, `Request`, `RequestRevision`, `ScheduleLock`, `ScheduleVersion`, `SolverRun`.
- Functions: `setUp:26`, `seed_year:31`, `clear:38`, `rows:41`, `test_clear_preserves_inputs_immutable_history_neighbors_and_wal_backup:44`, `test_clear_is_idempotent_without_second_backup_or_revision_bump:82`, `test_wrong_year_and_stale_preview_are_atomic:89`, `test_active_job_anywhere_blocks_clear:96`, `test_published_and_started_current_schedules_are_protected:103`, `test_planned_schedule_blocks_once_first_night_has_started:119`, `test_completed_jobs_archive_by_actual_results_not_snapshot_only:125`, `test_unapproved_draft_cannot_be_confirmed_after_clear:140`, `test_real_annual_after_clear_uses_new_inputs_and_confirms_new_baseline:149`, `test_partial_year_keeps_initial_anchor_and_checks_following_year_real_solver:166`, `test_rebuilt_year_conflict_with_following_year_does_not_save_partial_results:176`, `test_api_preview_and_clear_contract:194`, `test_backup_failure_leaves_year_and_revision_unchanged:204`, `test_request_contents_and_non_applied_statuses_survive_clear:211`, `job:130`.

## `validator/__init__.py`

Independent Validator 5.1: catalog, report contract and structural preflight.

- Imports: `validator.catalog`, `validator.catalog.BY_ID`, `validator.catalog.Coverage`, `validator.catalog.Kind`, `validator.catalog.RULES`, `validator.catalog.RuleSpec`, `validator.excel_schedule`, `validator.excel_schedule.read_schedule`, `validator.excel_schedule.write_schedule`, `validator.hard_rules`, `validator.hard_rules.validate_hard_rules`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`, `validator.result`, `validator.result.Finding`, `validator.result.RuleResult`, `validator.result.Severity`, `validator.result.Status`, `validator.result.ValidationReport`, `validator.structure`, `validator.structure.checkpoint_cells`, `validator.structure.validate_structure`, `validator.working_time`, `validator.working_time.validate_working_time`.
- Callers: .
- Direct model references: .
- Functions: .

## `validator/__main__.py`

CLI độc lập: chỉ đọc dữ liệu, không gọi solver hoặc sửa checkpoint.

- Imports: `argparse`, `core.data.data_loader`, `core.data.data_loader.load_data`, `core.engine.checkpoint`, `core.engine.checkpoint.fingerprints`, `core.engine.checkpoint.read_checkpoint`, `core.objectives.preference_checks`, `core.objectives.preference_checks.load_preferences`, `core.reporting.excel_report`, `core.reporting.excel_report.write_full_report`, `dataclasses`, `dataclasses.asdict`, `json`, `openpyxl.utils.exceptions`, `openpyxl.utils.exceptions.InvalidFileException`, `pathlib`, `pathlib.Path`, `validator`, `validator.RULES`, `validator.checkpoint_cells`, `validator.excel_schedule`, `validator.excel_schedule.read_schedule`, `validator.excel_schedule.write_schedule`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`, `validator.validate_structure`, `zipfile`, `zipfile.BadZipFile`.
- Callers: `tests.test_validator55`.
- Direct model references: .
- Functions: `main:14`.

## `validator/catalog.py`

Danh mục rule được đối chiếu với AutoShift 4.8; không phụ thuộc CP-SAT.

- Imports: `dataclasses`, `dataclasses.dataclass`, `enum`, `enum.Enum`.
- Callers: `autoshift5.services`, `scripts.document_reference`, `validator.__init__`, `validator.hard_rules`, `validator.quality`, `validator.result`, `validator.structure`.
- Direct model references: .
- Functions: `r:31`.

## `validator/engine_gate.py`

Mandatory pre-persistence gate; no CP-SAT dependency and no solver mutation.

- Imports: `core.engine.checkpoint`, `core.engine.checkpoint.write_checkpoint`, `dataclasses`, `dataclasses.dataclass`, `validator.quality`, `validator.quality.score_vector`, `validator.quality.validate_quality`, `validator.result`, `validator.result.ValidationReport`, `validator.structure`, `validator.structure.checkpoint_cells`.
- Callers: `core.engine.autoshift_engine`, `run_autoshift`, `tests.test_validator56`.
- Direct model references: .
- Functions: `check_candidate:21`, `validate_and_persist:45`, `__init__:10`.

## `validator/excel_schedule.py`

5.5: strict, read-only Excel roster import; optional checkpoint snapshot export.  The solver is not imported. Excel is an interchange format, not a source of employee rights, holiday definitions, requests, or objective proofs.

- Imports: `collections.abc`, `collections.abc.Mapping`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.time`, `io`, `io.BytesIO`, `openpyxl`, `openpyxl.Workbook`, `openpyxl.load_workbook`, `openpyxl.styles`, `openpyxl.styles.Alignment`, `openpyxl.styles.Font`, `openpyxl.styles.PatternFill`, `openpyxl.utils`, `openpyxl.utils.get_column_letter`, `openpyxl.worksheet.datavalidation`, `openpyxl.worksheet.datavalidation.DataValidation`, `pathlib`, `pathlib.Path`, `validator.result`, `validator.result.Status`, `validator.structure`, `validator.structure.grid_result`.
- Callers: `autoshift5.importer`, `tests.test_v50`, `validator.__init__`, `validator.__main__`.
- Direct model references: .
- Functions: `_xlsx:21`, `_header_date:28`, `read_schedule:40`, `write_schedule:98`, `values:59`.

## `validator/hard_rules.py`

5.2: kiểm tra mã lịch thực tế, độc lập CP-SAT; giờ làm để bước 5.3.

- Imports: `collections`, `collections.Counter`, `collections.abc`, `collections.abc.Mapping`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.objectives.preference_checks`, `core.objectives.preference_checks.validate_preferences`, `core.validation.admin_checks`, `core.validation.admin_checks.admin_allowed`, `core.validation.admin_checks.validate_admin_requests`, `core.validation.credit_checks`, `core.validation.credit_checks.check_work_credit`, `core.validation.credit_checks.demand_requirements`, `core.validation.sequence_checks`, `core.validation.sequence_checks.sequence_limits`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `datetime`, `datetime.date`, `datetime.timedelta`, `validator.catalog`, `validator.catalog.RULES`, `validator.result`, `validator.result.Finding`, `validator.result.RuleResult`, `validator.result.Severity`, `validator.result.Status`, `validator.result.ValidationReport`, `validator.structure`, `validator.structure.grid_result`, `validator.structure.history_result`.
- Callers: `autoshift5.input_data`, `autoshift5.replan`, `validator.__init__`, `validator.working_time`.
- Direct model references: .
- Functions: `config_result:22`, `validate_hard_rules:72`, `check:25`, `require:30`, `integer:32`, `employees:33`, `calendar:48`, `staffing:51`, `fail:83`, `finish:86`.

## `validator/quality.py`

5.4: score actual roster codes, without CP-SAT or reconstructing non-shift codes.

- Imports: `collections`, `collections.Counter`, `collections.abc`, `collections.abc.Mapping`, `collections.defaultdict`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.standard_credit`, `core.data.effective_staff`, `core.data.effective_staff.employee_on`, `core.objectives.rest_checks`, `core.objectives.rest_checks.rest_windows`, `core.objectives.rotation_checks`, `core.objectives.rotation_checks.preferred_rest_minutes`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.timedelta`, `validator.catalog`, `validator.catalog.BY_ID`, `validator.result`, `validator.result.Finding`, `validator.result.RuleResult`, `validator.result.Severity`, `validator.result.Status`, `validator.result.ValidationReport`, `validator.working_time`, `validator.working_time.validate_working_time`.
- Callers: `autoshift5.annual_fairness`, `autoshift5.api`, `autoshift5.business`, `autoshift5.business_api`, `autoshift5.cascade`, `autoshift5.importer`, `autoshift5.overtime_balance`, `autoshift5.replan_objectives`, `autoshift5.reporting`, `autoshift5.services`, `autoshift5.validation`, `autoshift5.validation_policy`, `autoshift5.worker`, `core.reporting.excel_report`, `scripts.benchmark_refactor`, `tests.test_admin_support`, `tests.test_effective_inputs`, `tests.test_v50`, `tests.test_validator54`, `tests.test_validator56`, `validator.__init__`, `validator.__main__`, `validator.engine_gate`.
- Direct model references: .
- Functions: `gap:19`, `deviation:22`, `measured:25`, `warn:28`, `score_vector:31`, `validate_quality:36`, `sum_for:57`, `code:81`, `off:82`.

## `validator/result.py`

Hợp đồng kết quả Validator: tách mức độ khỏi tình trạng thực thi.

- Imports: `dataclasses`, `dataclasses.asdict`, `dataclasses.dataclass`, `datetime`, `datetime.date`, `enum`, `enum.Enum`, `validator.catalog`, `validator.catalog.BY_ID`, `validator.catalog.Kind`, `validator.catalog.RULES`.
- Callers: `autoshift5.input_data`, `autoshift5.replan`, `tests.test_validator56`, `tests.test_work_time_toggle`, `validator.__init__`, `validator.engine_gate`, `validator.excel_schedule`, `validator.hard_rules`, `validator.quality`, `validator.structure`, `validator.working_time`.
- Direct model references: .
- Functions: `__post_init__:31`, `__post_init__:44`, `__post_init__:68`, `errors:73`, `warnings:75`, `hard_pending:77`, `verdict:79`, `hard_checks_complete:84`, `to_dict:85`.

## `validator/structure.py`

5.1: kiểm tra cấu trúc, chưa thực thi rule nghiệp vụ A/B/C/D.

- Imports: `collections.abc`, `collections.abc.Mapping`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.data.calendar_utils.previous_days`, `datetime`, `datetime.date`, `validator.catalog`, `validator.catalog.RULES`, `validator.result`, `validator.result.Finding`, `validator.result.RuleResult`, `validator.result.Severity`, `validator.result.Status`, `validator.result.ValidationReport`.
- Callers: `core.engine.autoshift_engine`, `tests.test_validator56`, `validator.__init__`, `validator.engine_gate`, `validator.excel_schedule`, `validator.hard_rules`.
- Direct model references: .
- Functions: `grid_result:11`, `history_result:36`, `validate_structure:57`, `checkpoint_cells:68`, `error:15`.

## `validator/working_time.py`

5.3: independent datetime checks; no CP-SAT or changes to solver rules.

- Imports: `collections.abc`, `collections.abc.Mapping`, `core.data.calendar_utils`, `core.data.calendar_utils.month_days`, `core.validation.sequence_checks`, `core.validation.sequence_checks.sequence_limits`, `core.validation.transition_checks`, `core.validation.transition_checks.transition_config`, `dataclasses`, `dataclasses.replace`, `datetime`, `datetime.date`, `datetime.datetime`, `datetime.time`, `datetime.timedelta`, `re`, `validator.hard_rules`, `validator.hard_rules.SHIFT`, `validator.hard_rules.validate_hard_rules`, `validator.result`, `validator.result.Finding`, `validator.result.RuleResult`, `validator.result.Severity`, `validator.result.Status`, `validator.result.ValidationReport`.
- Callers: `autoshift5.api`, `tests.test_validator54`, `tests.test_work_time_toggle`, `validator.__init__`, `validator.quality`.
- Direct model references: .
- Functions: `_clock:17`, `_interval:23`, `parse_work_policy:37`, `_stamp:64`, `_finding:67`, `_result:71`, `_shift_checks:75`, `_phi_check:101`, `validate_working_time:160`.
