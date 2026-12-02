"""Date-effective roles recorded inside the existing immutable rules snapshot."""
from dataclasses import replace


def employee_on(data, employee, day):
    rows = data.rules.get('staff_changes', {}).get(str(employee.id), [])
    for row in rows:
        if row['from'] <= str(day):
            employee = replace(employee, group=row['group'], is_leader=row['is_leader'],
                               allowed_shifts=tuple(row['allowed_shifts']))
    return employee


def shift_days(data, employee, days):
    return [d for d in days if employee_on(data, employee, d).group == 'SHIFT']


def admin_support_allowed(data, employee_id, day):
    """Inclusive dated exception wins; missing settings preserve existing rights."""
    config = data.rules.get('admin_support_permissions', {})
    for row in config.get('exceptions', []):
        if row['employee_id'] == employee_id and row['from'] <= str(day) <= row['until']:
            return row['allowed']
    return config.get('defaults', {}).get(str(employee_id), True)
