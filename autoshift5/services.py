"""Application use cases. Transactions are short; optimization happens elsewhere."""
from copy import deepcopy
from dataclasses import asdict
from datetime import date, datetime, timedelta, timezone
from uuid import uuid4
from sqlalchemy import select, delete
from sqlalchemy.orm import sessionmaker
from core.data.calendar_utils import month_days
from core.data.effective_staff import calendar_states
from core.validation.credit_checks import demand_requirements
from . import models as m
from .domain import Conflict, BoundaryConflict, Unsupported, deserialize, history_gaps, now, CODES, LOCAL_TZ
from .db import bump, revision, audit
from .repository import require, load_month, codes_for, snapshot, validation_for
from .version_service import save_version
from .validation import validate_month, boundary_report, frozen_cell


from .serialization import row_dict,job_dict


class Service:
    def __init__(self, engine):
        self.engine = engine
        self.sessions = sessionmaker(engine, expire_on_commit=False)

    def state(self):
        with self.sessions() as s:
            return dict(revision=revision(s), version='5.0.0')

    def months(self):
        with self.sessions() as s:
            return [row_dict(x) for x in s.scalars(select(m.PlanningMonth).order_by(m.PlanningMonth.year, m.PlanningMonth.month))]

    def calendar(self, month_id, version_id=None, *, input_only=False):
        with self.sessions() as s:
            return self.calendar_in_session(s,month_id,version_id,input_only=input_only)

    def calendar_in_session(self,s,month_id,version_id=None,*,input_only=False):
        """A historical view never needs current input validation to succeed."""
        month = require(s, m.PlanningMonth, month_id)
        selected = None if input_only else (version_id or month.current_version_id)
        v = require(s, m.ScheduleVersion, selected) if selected else None
        if v and v.month_id != month_id:
            raise ValueError('Phiên bản không thuộc tháng.')
        data,prefs = deserialize(require(s, m.InputSnapshot, v.snapshot_id).payload) if v else load_month(s,month_id,validate=False)
        days = month_days(data.year, data.month)
        req = s.scalars(select(m.Request).where(m.Request.day.between(days[0], days[-1]),
                    m.Request.status.notin_(['REJECTED', 'CANCELLED'])).order_by(m.Request.day, m.Request.employee_id)).all()
        locks = s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id == month_id)).all()
        return dict(revision=revision(s), month=row_dict(month), days=[dict(date=str(d), day=d.day, weekday=d.weekday(), holiday=d in data.holidays) for d in days],
            employees=[asdict(e) for e in data.employees], version=row_dict(v) if v else None,
            effective_staff=calendar_states(data),
            assignments=[dict(employee_id=i, day=str(d), code=c) for (i, d), c in codes_for(s, v.id).items()] if v else [],
            requests=[row_dict(r) for r in req],
            cancelled_requests=[row_dict(r) for r in s.scalars(select(m.Request).where(m.Request.day.between(days[0],days[-1]),m.Request.status=='CANCELLED'))],
            preferences=[asdict(p) for p in prefs], locks=[row_dict(l) for l in locks],
            demands=[dict(day=str(d), shift=k, count=n) for (d, k), n in demand_requirements(data).items()],
            validation=validation_for(s, v.id) if v else None, history_gaps=len(history_gaps(data)),
            validation_scope='SNAPSHOT' if v else 'CURRENT_INPUT',requests_scope='CURRENT_INPUT_OVERLAY',
            work_credit=data.rules['work_credit'], min_leaders_per_shift=data.rules['min_leaders_per_shift'],
            versions=[row_dict(x) for x in s.scalars(select(m.ScheduleVersion).where(m.ScheduleVersion.month_id == month_id).order_by(m.ScheduleVersion.created_at.desc()))])

    def requests(self):
        with self.sessions() as s:
            return [row_dict(r) for r in s.scalars(select(m.Request).order_by(m.Request.day, m.Request.employee_id))]

    def request_batch(self, payload):
        if payload.code == 'T':
            raise Unsupported('Core 4.9 chỉ sinh T cho ADMIN; yêu cầu cứng T chưa được hỗ trợ. Không lưu như rule có hiệu lực.')
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            ids = sorted(set(payload.employee_ids))
            for i in ids:
                require(s, m.Employee, i)
            conflicts = s.scalars(select(m.Request).where(m.Request.employee_id.in_(ids),
                 m.Request.day.between(payload.from_date, payload.to_date), m.Request.status.notin_(['REJECTED', 'CANCELLED']))).all()
            if {r.id for r in conflicts} != set(payload.replace_ids):
                raise Conflict('Yêu cầu xung đột; phải chỉ định chính xác replace_ids để hủy/thay thế: '+', '.join(r.id for r in conflicts))
            for r in conflicts:
                r.status = 'CANCELLED'
                r.revision += 1
                s.add(m.RequestRevision(request_id=r.id, revision=r.revision, payload={'status': 'CANCELLED', 'replaced': True}))
            s.flush()
            created = []
            for i in ids:
                d = payload.from_date
                while d <= payload.to_date:
                    month = s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year == d.year, m.PlanningMonth.month == d.month))
                    if month is None or s.get(m.MonthlySetting, (month.id, i)) is None:
                        raise ValueError(f'Chưa có kế hoạch/nhân sự ID {i} cho tháng {d.year}-{d.month}.')
                    rid = str(uuid4())
                    r = m.Request(id=rid, employee_id=i, day=d, code=payload.code, reason=payload.reason, status=payload.status, revision=1)
                    s.add(r)
                    s.flush()
                    s.add(m.RequestRevision(request_id=rid, revision=1, payload=dict(employee_id=i, day=str(d), code=payload.code, reason=payload.reason, status=payload.status)))
                    created.append(row_dict(r))
                    d += timedelta(days=1)
            for mid in {s.scalar(select(m.PlanningMonth.id).where(m.PlanningMonth.year==date.fromisoformat(str(r['day'])).year,
                        m.PlanningMonth.month==date.fromisoformat(str(r['day'])).month)) for r in created}:
                load_month(s, mid)  # Rights / ADMIN / fixed requests validated in the domain.
            audit(s, 'REQUEST_BATCH', ','.join(map(str,ids)), {'requests': [r['id'] for r in created], 'replaced': payload.replace_ids})
            return dict(revision=revision(s), requests=created)

    def request_transition(self, request_id, payload):
        transitions = {'DRAFT': {'SUBMITTED', 'CANCELLED'}, 'SUBMITTED': {'APPROVED', 'REJECTED', 'CANCELLED'},
                       'APPROVED': {'CANCELLED', 'REJECTED'}, 'APPLIED': {'CANCELLED'}, 'REJECTED': set(), 'CANCELLED': set()}
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            r = require(s, m.Request, request_id)
            if r.revision != payload.request_revision or payload.status not in transitions[r.status]:
                raise Conflict('Revision/trạng thái yêu cầu không cho phép chuyển trạng thái này.')
            r.status = payload.status
            r.revision += 1
            s.add(m.RequestRevision(request_id=r.id, revision=r.revision, payload=row_dict(r)))
            s.flush()
            month = s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==r.day.year, m.PlanningMonth.month==r.day.month))
            load_month(s, month.id)
            audit(s, 'REQUEST_STATUS', r.id, {'status': r.status})
            return dict(revision=revision(s), request=row_dict(r))

    def set_preference(self, payload):
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            month = s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==payload.day.year, m.PlanningMonth.month==payload.day.month))
            if month is None or s.get(m.MonthlySetting, (month.id, payload.employee_id)) is None:
                raise ValueError('Chưa có kế hoạch tháng/nhân sự.')
            p = s.scalar(select(m.Preference).where(m.Preference.employee_id==payload.employee_id, m.Preference.day==payload.day))
            if p is None:
                p = m.Preference(employee_id=payload.employee_id, day=payload.day)
                s.add(p)
            p.kind, p.shift, p.weight = payload.kind, payload.shift, payload.weight
            s.flush()
            load_month(s, month.id)
            audit(s, 'PREFERENCE', payload.employee_id, payload.model_dump(mode='json'))
            return dict(revision=revision(s), preference=row_dict(p))

    def employee(self, payload):
        if payload.group=='ADMIN' and (payload.is_leader or 1 in payload.allowed_shifts):
            raise ValueError('ADMIN không đi ca 1 hoặc làm phụ trách theo nghiệp vụ hiện tại.')
        if payload.group=='SHIFT' and not payload.allowed_shifts:
            raise ValueError('SHIFT cần ít nhất một quyền ca.')
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            e = s.get(m.Employee, payload.id)
            if e is None:
                e = m.Employee(id=payload.id)
                s.add(e)
            e.name, e.group, e.is_leader = payload.name.strip(), payload.group, payload.is_leader
            s.flush()
            for mid in set(payload.month_ids):
                month = require(s, m.PlanningMonth, mid)
                days = month_days(month.year, month.month)
                setting = s.get(m.MonthlySetting, (mid, payload.id))
                if setting is None:
                    pos = len(s.scalars(select(m.MonthlySetting).where(m.MonthlySetting.month_id==mid)).all())
                    setting = m.MonthlySetting(month_id=mid, employee_id=e.id, position=pos)
                    s.add(setting)
                setting.name, setting.group, setting.is_leader, setting.target_credit = e.name, e.group, e.is_leader, payload.target_credit
                # Replace grants inside this month; retain each outside portion.
                overlapping=list(s.scalars(select(m.Permission).where(m.Permission.employee_id==e.id,
                    m.Permission.valid_from<=days[-1],(m.Permission.valid_until.is_(None))|(m.Permission.valid_until>=days[0]))))
                remaining=[]
                for grant in overlapping:
                    if grant.valid_from<days[0]:remaining.append((grant.shift,grant.valid_from,days[0]-timedelta(days=1)))
                    if grant.valid_until is None or grant.valid_until>days[-1]:remaining.append((grant.shift,days[-1]+timedelta(days=1),grant.valid_until))
                    s.delete(grant)
                s.flush()
                # Retained portions may share the existing unique start key.
                segments={}
                for shift,first,last in remaining:
                    key=(shift,first)
                    if key not in segments or last is None or segments[key] is not None and last>segments[key]:segments[key]=last
                for (shift,first),last in segments.items():
                    existing=s.scalar(select(m.Permission).where(m.Permission.employee_id==e.id,m.Permission.shift==shift,m.Permission.valid_from==first))
                    if existing:
                        if last is None or existing.valid_until is not None and last>existing.valid_until:existing.valid_until=last
                    else:s.add(m.Permission(employee_id=e.id,shift=shift,valid_from=first,valid_until=last))
                s.add_all(m.Permission(employee_id=e.id, shift=k, valid_from=days[0], valid_until=days[-1]) for k in sorted(set(payload.allowed_shifts)))
                s.flush()
                load_month(s, mid)
            audit(s, 'EMPLOYEE', e.id, payload.model_dump(mode='json'))
            return dict(revision=revision(s), employee=row_dict(e))

    def rules(self, month_id, payload=None):
        with self.sessions.begin() as s:
            month = require(s, m.PlanningMonth, month_id)
            profile = require(s, m.RuleProfile, month.rule_profile_id)
            if payload is None:
                from validator.catalog import RULES
                return dict(profile=row_dict(profile), catalog=[asdict(r) for r in RULES], revision=revision(s))
            bump(s, payload.revision)
            rules = deepcopy(profile.rules)
            for key in ('max_consecutive_night_shifts', 'max_consecutive_shift_days', 'min_rest_hours', 'min_leaders_per_shift', 'min_previous_day_staff'):
                rules[key] = getattr(payload, key)
            for key in ('balance_shift_types', 'balance_night_shifts', 'balance_holiday_shifts', 'balance_weekend_shifts', 'balance_rest_days', 'minimize_shift_changes', 'honor_preferences'):
                rules.setdefault('optimization', {})[key] = getattr(payload, key)
            new = m.RuleProfile(name=f'Tháng {month_id} revision {revision(s)}', revision=revision(s), rules=rules, work_policy=profile.work_policy)
            s.add(new)
            s.flush()
            month.rule_profile_id = new.id
            s.flush()
            load_month(s, month_id)
            audit(s, 'RULE_REVISION', new.id, payload.model_dump(mode='json'))
            return dict(revision=revision(s), profile=row_dict(new))

    def calendar_config(self, month_id, payload):
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            month = require(s, m.PlanningMonth, month_id)
            days = set(month_days(month.year, month.month))
            if len(payload.holidays) != len(set(payload.holidays)) or not set(payload.holidays)<=days:
                raise ValueError('Ngày lễ trùng hoặc ngoài tháng.')
            s.execute(delete(m.Holiday).where(m.Holiday.month_id==month_id))
            s.add_all(m.Holiday(month_id=month_id, day=d) for d in payload.holidays)
            seen = set()
            for row in payload.demands:
                row = row.model_dump()
                d, shift, count = date.fromisoformat(str(row['day'])), row['shift'], row['count']
                if d not in days or type(shift) is not int or shift not in (1, 2, 3) or type(count) is not int or (d, shift) in seen:
                    raise ValueError('Nhu cầu sai ngày/ca/số người hoặc trùng.')
                seen.add((d, shift))
                require(s, m.Demand, (month_id, d, shift)).count = count
            month.assumptions, month.input_confirmed = payload.assumptions, payload.input_confirmed
            s.flush()
            load_month(s, month_id)
            audit(s, 'CALENDAR_CONFIG', month_id, payload.model_dump(mode='json'))
            return dict(revision=revision(s))

    def lock(self, payload):
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            month = require(s, m.PlanningMonth, payload.month_id)
            if payload.day not in month_days(month.year, month.month):
                raise ValueError('Ngày khóa ngoài tháng.')
            for i in set(payload.employee_ids):
                require(s, m.MonthlySetting, (month.id, i))
                obj = s.get(m.ScheduleLock, (month.id, i, payload.day))
                if payload.locked and obj is None:
                    s.add(m.ScheduleLock(month_id=month.id, employee_id=i, day=payload.day, reason=payload.reason))
                elif not payload.locked and obj is not None:
                    s.delete(obj)
            audit(s, 'LOCK', month.id, payload.model_dump(mode='json'))
            return dict(revision=revision(s))

    def compare(self, left, right):
        from .domain import changed_cells
        with self.sessions() as s:
            a, b = require(s, m.ScheduleVersion, left), require(s, m.ScheduleVersion, right)
            if a.month_id != b.month_id:
                raise ValueError('Chỉ so sánh phiên bản cùng tháng.')
            changes = changed_cells(codes_for(s, left), codes_for(s, right),allow_roster_change=True)
            return dict(changed_cells=len(changes), changes=changes, before=validation_for(s, left), after=validation_for(s, right))

    def confirm(self, version_id, payload):
        with self.sessions.begin() as s:
            from .business import approved_guard
            approved_guard(s, require(s,m.ScheduleVersion,version_id).month_id)
            bump(s, payload.revision)
            v = require(s, m.ScheduleVersion, version_id)
            context=require(s,m.InputSnapshot,v.snapshot_id).payload.get('_context',{})
            if context.get('cascade_job_id'):
                raise Conflict('Bản nháp thuộc gói sửa liên kết. Duyệt toàn bộ gói trong kết quả Solver để tránh áp dụng một phần.')
            if v.source=='ANNUAL':
                raise Conflict('Duyệt toàn bộ kế hoạch năm để giữ V0 nguyên tử, không duyệt từng tháng riêng.')
            month = require(s, m.PlanningMonth, v.month_id)
            if v.status != 'DRAFT':
                raise Conflict('Phiên bản đã xác nhận là bất biến. Khôi phục/chỉnh sửa bằng phiên bản con mới.')
            if month.current_version_id != payload.expected_current_version_id:
                raise Conflict('Lịch áp dụng hoặc dữ liệu đầu vào đã đổi; chạy/kiểm tra lại bản nháp trước khi duyệt.')
            from .input_dependencies import assert_versions_current
            assert_versions_current(s,[v],payload.revision)
            data, prefs = load_month(s, month.id)
            profile = require(s, m.RuleProfile, month.rule_profile_id)
            codes = codes_for(s, v.id)
            report = validate_month(data, codes, prefs, profile.work_policy)
            if month.current_version_id:
                from .validation import shift_start
                current=codes_for(s,month.current_version_id)
                current_version=require(s,m.ScheduleVersion,month.current_version_id)
                locks={(l.employee_id,l.day) for l in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==month.id))}
                for key,c in codes.items():
                    if key in current and c!=current[key] and (current_version.status=='ACTUAL' or key in locks or
                            shift_start(data,key[1],current[key])<=now() or shift_start(data,key[1],c)<=now()):
                        raise Conflict('Không áp dụng thay đổi lên lịch thực tế đã chốt, ô khóa hoặc ca/ngày đã bắt đầu.')
            self._check_neighbors(s, data, codes)
            if payload.status in ('PUBLISHED', 'ACTUAL') and (report.hard_pending or history_gaps(data)):
                raise Conflict('Chưa đủ giờ phi ca/lịch sử. Có thể duyệt PLANNED với nhãn INCOMPLETE; chưa thể công bố/chốt thực tế.')
            v.status, v.confirmed_at = payload.status, now()
            month.current_version_id = v.id
            snap = require(s, m.InputSnapshot, v.snapshot_id)
            for rid in snap.payload.get('_context', {}).get('request_ids', []):
                r = require(s, m.Request, rid)
                if r.status == 'APPROVED' and codes.get((r.employee_id, r.day)) == r.code:
                    r.status, r.revision = 'APPLIED', r.revision+1
                    s.add(m.RequestRevision(request_id=r.id, revision=r.revision, payload={'status': 'APPLIED', 'version_id': v.id}))
            audit(s, 'CONFIRM_VERSION', v.id, payload.model_dump(mode='json'))
            return dict(revision=revision(s), version_id=v.id, status=v.status)

    def _check_neighbors(self, s, data, codes, *, excluded_month_ids=()):
        first, *_, last = month_days(data.year, data.month)
        reports = []
        for day, side in ((first-timedelta(days=1), 'left'), (last+timedelta(days=1), 'right')):
            other = s.scalar(select(m.PlanningMonth).where(m.PlanningMonth.year==day.year, m.PlanningMonth.month==day.month))
            if not other or other.id in excluded_month_ids or not other.current_version_id:
                continue
            v = require(s, m.ScheduleVersion, other.current_version_id)
            snap = require(s, m.InputSnapshot, v.snapshot_id)
            od, op = deserialize(snap.payload)
            from .schedule_sources import boundary_codes
            oc,_ = boundary_codes(s, other)
            r = boundary_report(od, oc, data, codes, prefs=(), work_policy=None) if side=='left' else boundary_report(data, codes, od, oc, prefs=op, work_policy=snap.work_policy)
            if r['errors']:
                findings=[f for rule in r['report']['rules'] for f in rule['findings'] if f['severity']=='ERROR']
                details={k:r[k] for k in ('left','right','verdict','errors','hard_pending')}
                details['findings']=findings
                raise BoundaryConflict('Lịch mới gây lỗi biên tháng '+r['left']+' / '+r['right']+'. Bật “Cho phép sửa liên kết các tháng sau” khi chạy FRESH/REPAIR để tìm gói sửa. Không lưu phương án này.',details)
            reports.append(r)
        return reports

    def edit_draft(self, version_id, payload, *, restore=False):
        with self.sessions.begin() as s:
            bump(s, payload.revision)
            old = require(s, m.ScheduleVersion, version_id)
            if require(s,m.InputSnapshot,old.snapshot_id).payload.get('_context',{}).get('cascade_job_id') and old.status=='DRAFT':
                raise Conflict('Bản nháp liên kết cần giữ nguyên cả gói. Sửa yêu cầu và chạy lại gói trước khi duyệt.')
            if not restore and old.status != 'DRAFT':
                raise Conflict('Chỉ chỉnh sửa ô trên bản nháp. Dùng khôi phục để tạo bản con từ lịch đã xác nhận.')
            data, prefs = load_month(s, old.month_id)
            month = require(s, m.PlanningMonth, old.month_id)
            current = codes_for(s, month.current_version_id) if month.current_version_id else codes_for(s, old.id)
            codes = codes_for(s, old.id)
            locks = {(l.employee_id, l.day) for l in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==old.month_id))}
            allowed = set(month_days(data.year, data.month))
            for edit in getattr(payload, 'edits', []):
                if (edit.employee_id, edit.day) not in codes:
                    raise ValueError('Ô ngoài lịch.')
                codes[edit.employee_id, edit.day] = edit.code
            from .validation import shift_start
            for key in codes:
                if codes[key] != current.get(key) and (frozen_cell(data, key, current, now(), locks, allowed) or shift_start(data, key[1], codes[key])<=now()):
                    raise Conflict('Không sửa ô khóa hoặc ca/ngày đã bắt đầu.')
            profile = require(s, m.RuleProfile, month.rule_profile_id)
            report = validate_month(data, codes, prefs, profile.work_policy)
            self._check_neighbors(s, data, codes)
            snap = snapshot(s, month.id, context={'request_ids': []})
            from validator.quality import score_vector
            v = save_version(s, month.id, snap, codes, report.to_dict(), source='RESTORE' if restore else 'MANUAL',
                             parent=old.id, scores=score_vector(report))
            audit(s, 'DRAFT_CHILD', v.id, {'parent': old.id})
            return dict(revision=revision(s), version_id=v.id)

    def enqueue(self, payload):
        if payload.mode=='BALANCE':
            from .year_service import enqueue_balance
            return enqueue_balance(self,payload)
        if payload.cascade:
            from .cascade_service import enqueue_cascade
            return enqueue_cascade(self,payload)
        from .repository import application_sources
        with self.sessions.begin() as s:
            if revision(s) != payload.revision:
                raise Conflict('Dữ liệu đã đổi; tải lại trước khi chạy Solver.')
            if s.scalar(select(m.SolverRun.id).where(m.SolverRun.status.in_(['QUEUED','RUNNING','CANCELLING']))):
                raise Conflict('Đang có job Solver trên workspace; đợi hoặc hủy job trước.')
            if payload.mode=='ANNUAL':
                plan = require(s, m.AnnualPlan, payload.annual_plan_id)
                if plan.baseline_frozen:
                    raise Conflict('V0 năm đã khóa. Tạo kế hoạch mới hoặc dùng REPAIR từng tháng.')
                months = s.scalars(select(m.PlanningMonth).where(m.PlanningMonth.annual_plan_id==plan.id).order_by(m.PlanningMonth.year, m.PlanningMonth.month)).all()
                if not months or len(months)>12:
                    raise ValueError('Kế hoạch cần 1..12 tháng.')
                pairs = [(x.year, x.month) for x in months]
                if any((a[0]*12+a[1]+1)!=(b[0]*12+b[1]) for a, b in zip(pairs,pairs[1:])):
                    raise ValueError('Các tháng ANNUAL phải liên tiếp.')
                if any(not x.input_confirmed and not x.assumptions.strip() for x in months):
                    raise ValueError('Dữ liệu tương lai phải xác nhận hoặc có giả định rõ ràng.')
            else:
                months = [require(s, m.PlanningMonth, payload.month_id)]
                from .business import approved_guard, lifecycle
                approved_guard(s, months[0].id)
                lifecycle(s, months[0].id)
            # FRESH is the explicit choice to rebuild the whole month using all
            # approved inputs. RESUME remains a quality-only continuation; new
            # requests on a confirmed schedule should normally use REPAIR.
            if payload.mode == 'RESUME' and months[0].current_version_id:
                days=month_days(months[0].year,months[0].month)
                if s.scalar(select(m.Request.id).where(m.Request.day.between(days[0],days[-1]),m.Request.status=='APPROVED').limit(1)):
                    raise Conflict('Lịch nền đã có yêu cầu mới chưa áp dụng. Dùng REPAIR để bảo toàn ổn định của lịch.')
            baseline = payload.baseline_version_id or (months[0].current_version_id if payload.mode in ('RESUME','REPAIR') else None)
            if payload.mode in ('RESUME','REPAIR'):
                from .business import repair_reference
                baseline=payload.baseline_version_id or repair_reference(s,months[0])[0] or baseline
            if payload.mode in ('RESUME','REPAIR') and baseline is None:
                raise ValueError('Chế độ này cần một phiên bản tham chiếu đầy đủ mã.')
            if baseline and require(s, m.ScheduleVersion, baseline).month_id != months[0].id:
                raise ValueError('Lịch tham chiếu không thuộc tháng.')
            selected = [require(s, m.Request, rid) for rid in set(payload.request_ids)]
            if payload.mode=='REPAIR':
                if payload.as_of is None:
                    raise ValueError('REPAIR cần as_of có múi giờ.')
                # Stability may reference a chosen draft, but elapsed assignments
                # must agree with the actual applied schedule, never an older V0.
                month=months[0]
                if month.current_version_id and baseline!=month.current_version_id:
                    anchor=codes_for(s,month.current_version_id);reference=codes_for(s,baseline)
                    from .validation import shift_start
                    freeze_data,_=load_month(s,month.id)
                    mismatches=[(i,d,c,reference.get((i,d))) for (i,d),c in anchor.items()
                                if c!=reference.get((i,d)) and min(shift_start(freeze_data,d,c),shift_start(freeze_data,d,reference.get((i,d))))<=payload.as_of]
                    if mismatches:
                        i,d,c,old=mismatches[0]
                        raise Conflict(f'Lịch tham chiếu cũ khác lịch đang áp dụng tại ID {i}, {d}: {old} / {c}; ca/ngày đã bắt đầu. Chọn lịch đang áp dụng làm nền REPAIR, giữ nguyên V0.')
                if any(r.day.year != months[0].year or r.day.month != months[0].month for r in selected):
                    raise Unsupported('REPAIR yêu cầu xuyên tháng chưa hỗ trợ mô hình liên kết. Không chạy và không lưu một phần.')
                if any(r.status not in ('APPROVED','APPLIED','CANCELLED') for r in selected):
                    raise ValueError('Chỉ REPAIR yêu cầu đã duyệt/áp dụng hoặc đã hủy rõ ràng.')
                pending = s.scalars(select(m.Request.id).where(m.Request.day.between(date(months[0].year, months[0].month, 1), month_days(months[0].year, months[0].month)[-1]), m.Request.status=='APPROVED')).all()
                if not set(pending)<=set(payload.request_ids):
                    raise Conflict('Cần chọn tất cả yêu cầu đã duyệt chưa áp dụng trong tháng để không bỏ yêu cầu bắt buộc.')
            from .input_dependencies import KEY,capture
            from .overtime import current_policy
            prepared={mo.id:(*load_month(s,mo.id),require(s,m.RuleProfile,mo.rule_profile_id).work_policy) for mo in months}
            dependencies=capture(s,[mo.id for mo in months],prepared=prepared,
                include_year=payload.mode=='ANNUAL' or payload.mode=='REPAIR' and payload.repair_balance or payload.mode=='FRESH' and current_policy(s)['enabled'])
            snapshots = []
            for month in months:
                locks = [dict(employee_id=l.employee_id, day=str(l.day)) for l in s.scalars(select(m.ScheduleLock).where(m.ScheduleLock.month_id==month.id))]
                days=month_days(month.year,month.month)
                applied_request_ids=payload.request_ids if payload.mode=='REPAIR' else list(s.scalars(select(m.Request.id).where(
                    m.Request.day.between(days[0],days[-1]),m.Request.status=='APPROVED')))
                context = dict(baseline=baseline if len(months)==1 else None, current_version=month.current_version_id,
                               request_ids=applied_request_ids, locks=locks, options=payload.model_dump(mode='json'))
                context[KEY]=dependencies
                data,prefs,policy=prepared[month.id]
                snap = snapshot(s, month.id, data=data,prefs=prefs,context=context,work_policy=policy)
                snapshots.append(snap.id)
            balance_context={}
            from .overtime import current_policy
            if (payload.mode=='REPAIR' and payload.repair_balance) or (payload.mode=='FRESH' and current_policy(s)['enabled']):
                from .repair_balance_context import capture_context
                balance_context={'repair_balance_context':capture_context(s,months)}
            run = m.SolverRun(id=str(uuid4()), scope_key='workspace', month_id=payload.month_id,
                              annual_plan_id=payload.annual_plan_id, mode=payload.mode, status='QUEUED', revision=revision(s),
                              options={**payload.model_dump(mode='json'), 'baseline_version_id': baseline,**balance_context,KEY:dependencies}, snapshots=snapshots)
            s.add(run)
            s.flush()
            audit(s, 'SOLVER_QUEUED', run.id, run.options)
            return row_dict(run)

    def jobs(self):
        with self.sessions() as s:
            return [job_dict(j) for j in s.scalars(select(m.SolverRun).order_by(m.SolverRun.created_at.desc()).limit(100))]

    def job(self, job_id):
        with self.sessions() as s:
            return job_dict(require(s, m.SolverRun, job_id))
