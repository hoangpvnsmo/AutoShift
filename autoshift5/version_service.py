"""Create an immutable version and advance its draft lifecycle in one transaction."""
from uuid import uuid4
from datetime import date
from . import models as m
from .domain import assert_grid,changed_cells
from .schedule_sources import require,codes_for
from .business import draft_saved


def save_version(s, month_id, snap, codes, validation, *, source, parent=None, proof=None, scores=None,
                 repair=None, status='DRAFT'):
    from .domain import deserialize
    data, _ = deserialize(snap.payload)
    assert_grid(data, codes)
    if validation['errors']:
        raise ValueError('Validator từ chối lịch có lỗi cứng.')
    month = require(s, m.PlanningMonth, month_id)
    v = m.ScheduleVersion(id=str(uuid4()), month_id=month_id, parent_version_id=parent,
          annual_baseline_id=month.baseline_version_id, snapshot_id=snap.id, status='DRAFT', source=source,
          proof=proof or {'status': 'NOT_PROVEN'}, validation_status=validation['verdict'], input_revision=snap.revision)
    s.add(v)
    s.flush()
    s.add_all(m.Assignment(version_id=v.id, employee_id=i, day=d, code=c) for (i, d), c in codes.items())
    s.add(m.ValidationResult(version_id=v.id, payload={**validation, 'repair': repair}))
    if scores:
        s.add_all(m.ObjectiveScore(version_id=v.id, layer=str(j), value=list(row)) for j, row in enumerate(scores))
    if repair is not None:
        s.add(m.ObjectiveScore(version_id=v.id, layer='REPAIR', value=repair['vector']))
    if parent:
        before=codes_for(s,parent)
        # New roster members have no prior assignment; their addition is recorded
        # in the immutable input snapshot, not as a fictional OFF assignment.
        common={k:codes[k] for k in codes if k in before}
        s.add_all(m.ScheduleChange(version_id=v.id, employee_id=c['employee_id'], day=date.fromisoformat(c['day']),
                                  before=c['before'], after=c['after']) for c in changed_cells({k:before[k] for k in common}, common))
    s.flush()
    if status != 'DRAFT':
        v.status = status
        s.flush()
    if status == 'DRAFT':
        draft_saved(s, v)
    return v
