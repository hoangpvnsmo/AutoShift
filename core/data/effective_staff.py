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
