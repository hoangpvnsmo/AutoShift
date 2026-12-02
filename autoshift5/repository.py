"""Persist immutable input snapshots; read helpers remain import-compatible."""
from uuid import uuid4
from sqlalchemy import select
from . import models as m
from .domain import serialize,digest
from .db import revision
from .schedule_sources import require,codes_for
from .input_data import load_month,align_reference
from .provenance import application_sources,runtime_versions


def snapshot(s, month_id, *, data=None, prefs=None, context=None, work_policy=...):
    if data is None:
        data, prefs = load_month(s, month_id)
    raw = serialize(data, prefs or ())
    context=dict(context or {})
    from .input_dependencies import KEY,for_snapshot
    if KEY not in context:context[KEY]=for_snapshot(s,month_id,context)
    raw['_context'] = context
    raw['_runtime_versions']=runtime_versions()
    profile = require(s, m.RuleProfile, require(s, m.PlanningMonth, month_id).rule_profile_id)
    snap = m.InputSnapshot(id=str(uuid4()), month_id=month_id, revision=revision(s),
        digest=digest(raw), payload=raw, source_hashes=application_sources(), work_policy=profile.work_policy if work_policy is ... else work_policy)
    s.add(snap)
    s.flush()
    return snap


def validation_for(s, version_id):
    return s.scalar(select(m.ValidationResult).where(m.ValidationResult.version_id == version_id).order_by(m.ValidationResult.id.desc())).payload
