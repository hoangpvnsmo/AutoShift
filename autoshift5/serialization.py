"""API serialization, including local-time presentation and legacy job labels."""
from datetime import datetime,timezone
from .domain import LOCAL_TZ


def row_dict(row):
    result={c.name: getattr(row, c.name) for c in row.__table__.columns}
    for key,value in result.items():
        if isinstance(value,datetime):
            result[key]=(value if value.tzinfo else value.replace(tzinfo=timezone.utc)).astimezone(LOCAL_TZ)
    return result


def job_dict(job):
    data=row_dict(job)
    # Older workers classified every Conflict as STALE. Correct the displayed
    # classification without rewriting historical job or schedule records.
    if data['status']=='STALE' and (data.get('error') or '').startswith('Lịch mới gây lỗi biên tháng '):
        data['status']='BOUNDARY_CONFLICT'
        data['stage']='Không lưu: lịch mới xung đột với lịch tháng liền kề.'
    return data
