"""Dependency validity is distinct from concurrent-write CAS."""
from datetime import date
from tests.test_v50 import DBCase,fixture,seed_month,ASOF
from autoshift5 import models as m,business
from autoshift5.business_api import Approval
from autoshift5.db import bump,revision
from autoshift5.domain import Conflict
from autoshift5.input_dependencies import capture,assert_current,assert_versions_current
from autoshift5.repository import snapshot
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.schemas import JobInput,ConfirmInput
from autoshift5.worker import execute


class DependencyTests(DBCase):
    def draft(self):
        data,codes,mid=self.seed()
        with self.service.sessions.begin() as s:
            snap=snapshot(s,mid)
            v=save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR')
            return mid,v.id

    def test_unrelated_year_change_does_not_block_approval(self):
        mid,vid=self.draft()
        with self.service.sessions.begin() as s:
            seed_month(s,*fixture(2030,4));bump(s,1)
        result=business.approve(self.service,mid,Approval(revision=2,actor='Leader'))
        self.assertEqual(result['revision'],3)
        with self.service.sessions() as s:
            self.assertEqual(s.get(m.BusinessSchedule,mid).v1_id,vid)

    def test_local_lock_change_invalidates_and_rolls_back_approval(self):
        mid,_=self.draft()
        with self.service.sessions.begin() as s:
            s.add(m.ScheduleLock(month_id=mid,employee_id=1,day=date(2028,1,1)));bump(s,1)
        with self.assertRaisesRegex(Conflict,'month:'):
            business.approve(self.service,mid,Approval(revision=2,actor='Leader'))
        with self.service.sessions() as s:
            self.assertEqual(revision(s),2)
            self.assertIsNone(s.get(m.BusinessSchedule,mid).approved_at)

    def test_queued_repair_survives_unrelated_change_but_cas_remains(self):
        _,_,mid=self.seed(fixed=True)
        with self.service.sessions() as s:old=s.get(m.PlanningMonth,mid).current_version_id
        job=self.service.enqueue(JobInput(revision=1,mode='REPAIR',month_id=mid,as_of=ASOF,budget=4,repair_balance=False))
        with self.service.sessions.begin() as s:seed_month(s,*fixture(2030,4));bump(s,1)
        execute(self.engine,job['id']);result=self.service.job(job['id'])
        self.assertEqual(result['status'],'SUCCEEDED',result['error'])
        vid=result['result']['version_ids'][0]
        with self.assertRaises(Conflict):self.service.confirm(vid,ConfirmInput(revision=1,expected_current_version_id=old))
        self.service.confirm(vid,ConfirmInput(revision=2,expected_current_version_id=old))
        with self.service.sessions() as s:self.assertEqual(s.get(m.PlanningMonth,mid).current_version_id,vid)

    def test_year_dependencies_include_future_inputs(self):
        _,_,mid=self.seed()
        with self.service.sessions.begin() as s:
            future=seed_month(s,*fixture(2028,8));manifest=capture(s,[mid],include_year=True)
            s.add(m.Holiday(month_id=future,day=date(2028,8,1),note='Exception'));s.flush()
            with self.assertRaisesRegex(Conflict,'ledger:'):assert_current(s,manifest)

    def test_physical_neighbor_changes_invalidate_but_distant_v2_is_not_ledger(self):
        mid,_=self.draft();business.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        with self.service.sessions.begin() as s:
            feb=seed_month(s,*fixture(2028,2));aug=seed_month(s,*fixture(2028,8))
            far=capture(s,[aug],include_year=True);near=capture(s,[feb])
            cell=s.get(m.OperationalAssignment,(mid,1,date(2028,1,31)))
            cell.code='OFF' if cell.code!='OFF' else '1';s.flush()
            assert_current(s,far)
            with self.assertRaises(Conflict):assert_current(s,near)

    def test_old_snapshot_without_dependency_proof_uses_conservative_guard(self):
        mid,vid=self.draft()
        with self.service.sessions() as s:
            # Read-only stand-in for a historical snapshot, no history mutation.
            from types import SimpleNamespace
            v=s.get(m.ScheduleVersion,vid)
            class OldSession:
                def get(self,model,key):
                    return SimpleNamespace(payload={}) if model is m.InputSnapshot else s.get(model,key)
            with self.assertRaises(Conflict):assert_versions_current(OldSession(),[v],2)

    def test_annual_member_requires_atomic_plan_confirmation(self):
        mid,vid=self.draft()
        with self.service.sessions.begin() as s:s.get(m.ScheduleVersion,vid).source='ANNUAL'
        with self.service.sessions() as s:old=s.get(m.PlanningMonth,mid).current_version_id
        with self.assertRaisesRegex(Conflict,'toàn bộ kế hoạch'):
            self.service.confirm(vid,ConfirmInput(revision=1,expected_current_version_id=old))
