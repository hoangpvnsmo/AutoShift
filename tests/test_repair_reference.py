"""A migrated applied schedule is a reference, not an inferred V1 approval."""
from dataclasses import replace
from datetime import datetime,date
from sqlalchemy import select
from tests.test_v50 import DBCase,fixture
from autoshift5 import models as m
from autoshift5.business import lifecycle,repair_reference
from autoshift5.repository import load_month, snapshot, codes_for
from autoshift5.version_service import save_version
from autoshift5.schemas import RequestBatch,JobInput
from autoshift5.domain import Conflict,LOCAL_TZ
from autoshift5.validation import validate_month
from autoshift5.repair import repair_schedule,RepairOptions
from core.data.models import Request


class ReferenceTests(DBCase):
    def prepare_legacy(self):
        data,codes,mid=self.seed()
        with self.service.sessions() as s:original=s.get(m.PlanningMonth,mid).baseline_version_id
        self.service.request_batch(RequestBatch(revision=1,employee_ids=[7],from_date=date(2028,1,1),to_date=date(2028,1,1),code='BKD'))
        with self.service.sessions.begin() as s:
            updated,_=load_month(s,mid)
            current=dict(codes);current[7,date(2028,1,1)]='BKD';current[10,date(2028,1,1)]='2'
            snap=snapshot(s,mid)
            v=save_version(s,mid,snap,current,validate_month(updated,current).to_dict(),source='FRESH',status='PLANNED')
            s.get(m.PlanningMonth,mid).current_version_id=v.id
            row=lifecycle(s,mid)
            self.assertIsNone(row.approved_at);self.assertIsNone(row.v1_id)
            return mid,original,v.id

    def test_default_legacy_reference_keeps_elapsed_applied_cells_without_approving_v1(self):
        mid,v0,current=self.prepare_legacy()
        with self.service.sessions() as s:
            self.assertEqual(repair_reference(s,s.get(m.PlanningMonth,mid)),(current,'CURRENT_LEGACY'))
            request_ids=list(s.scalars(select(m.Request.id)))
        job=self.service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mid,request_ids=request_ids,as_of=datetime(2028,1,2,tzinfo=LOCAL_TZ)))
        self.assertEqual(job['options']['baseline_version_id'],current)
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.PlanningMonth,mid).baseline_version_id,v0)
            self.assertIsNone(s.get(m.BusinessSchedule,mid).approved_at)

    def test_explicit_old_v0_cannot_rewrite_elapsed_applied_assignments(self):
        mid,v0,_=self.prepare_legacy()
        with self.service.sessions() as s:request_ids=list(s.scalars(select(m.Request.id)))
        with self.assertRaisesRegex(Conflict,'ca/ngày đã bắt đầu'):
            self.service.enqueue(JobInput(revision=2,mode='REPAIR',month_id=mid,baseline_version_id=v0,request_ids=request_ids,as_of=datetime(2028,1,2,tzinfo=LOCAL_TZ)))
        with self.service.sessions() as s:self.assertFalse(s.scalars(select(m.SolverRun)).all())

    def test_frozen_request_conflict_names_the_employee_date_and_codes(self):
        data,codes=fixture()
        data=replace(data,requests=(Request(1,date(2028,1,1),'OFF'),))
        result=repair_schedule(data,codes,options=RepairOptions(as_of=datetime(2028,1,2,tzinfo=LOCAL_TZ)))
        self.assertEqual(result.status,'INFEASIBLE')
        self.assertEqual(result.proof['reason'],'FIXED_REQUEST_CONFLICT')
        self.assertIn('Test 1',result.proof['message']);self.assertIn('2028-01-01',result.proof['message'])
        self.assertEqual(result.proof['conflicts'][0]['baseline'],'1')
        self.assertEqual(result.proof['conflicts'][0]['requested'],'OFF')
