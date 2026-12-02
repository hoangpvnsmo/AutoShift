"""Date-effective roles recorded inside the existing immutable rules snapshot."""
from dataclasses import dataclass,replace
from .models import Employee


@dataclass(frozen=True)
class EffectiveEmployee(Employee):
    active: bool = True
    support_allowed: bool = True


def employee_on(data, employee, day):
    # Relational grants are compiled by the loader, never edited as a second
    # configuration. Existing explicit staff_changes keep their precedence.
    grants=data.rules.get('dated_shift_permissions',{}).get(str(employee.id))
    if grants is not None:
        employee=replace(employee,allowed_shifts=tuple(sorted({r['shift'] for r in grants if r['from']<=str(day)<=r['until']})))
    rows = data.rules.get('staff_changes', {}).get(str(employee.id), [])
    for row in rows:
        if row['from'] <= str(day):
            employee = replace(employee, group=row['group'], is_leader=row['is_leader'],
                               allowed_shifts=tuple(row['allowed_shifts']))
    return EffectiveEmployee(employee.id,employee.name,employee.group,employee.is_leader,
        employee.allowed_shifts,employee.target_credit,employee.group!='INACTIVE',admin_support_allowed(data,employee.id,day))


def shift_days(data, employee, days):
    return [d for d in days if employee_on(data, employee, d).group == 'SHIFT']


def calendar_states(data):
    """Only changing employees need a daily projection in API presentation."""
    from .calendar_utils import month_days
    config=data.rules.get('admin_support_permissions',{})
    ids=set(data.rules.get('staff_changes',{}))|set(data.rules.get('dated_shift_permissions',{}))|set(config.get('defaults',{}))
    ids.update(str(row['employee_id']) for row in config.get('exceptions',[]))
    out={}
    for employee in data.employees:
        if str(employee.id) not in ids:continue
        rows={}
        for day in month_days(data.year,data.month):
            e=employee_on(data,employee,day)
            rows[str(day)]=dict(group=e.group,is_leader=e.is_leader,allowed_shifts=list(e.allowed_shifts),active=e.active,support_allowed=e.support_allowed)
        out[employee.id]=rows
    return out


def admin_support_allowed(data, employee_id, day):
    """Inclusive dated exception wins; missing settings preserve existing rights."""
    config = data.rules.get('admin_support_permissions', {})
    for row in config.get('exceptions', []):
        if row['employee_id'] == employee_id and row['from'] <= str(day) <= row['until']:
            return row['allowed']
    return config.get('defaults', {}).get(str(employee_id), True)
