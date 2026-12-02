from dataclasses import replace
from datetime import date
from tests.test_v50 import DBCase,fixture
from core.data.models import Request
from validator.working_time import validate_working_time
from validator.result import Status
from autoshift5 import models as m,business as b
from autoshift5.repository import snapshot, codes_for, load_month, require
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.validation_policy import set_work_time_enabled
from autoshift5.schemas import RequestBatch
from autoshift5.business_api import Approval
from autoshift5.domain import Conflict,deserialize


class WorkTimeToggleTests(DBCase):
    def example(self):
        data,codes=fixture();codes[7,date(2028,1,1)]='DT';codes[10,date(2028,1,1)]='2'
        return replace(data,requests=(Request(7,date(2028,1,1),'DT'),)),codes

    def test_only_explicit_false_skips_nonshift_hours(self):
        data,codes=self.example()
        strict=validate_working_time(data,codes)
        self.assertIn('B_WORK_TIME',strict.hard_pending)
        waived=validate_working_time(replace(data,rules={**data.rules,'validate_nonshift_work_time':False}),codes)
        rule=next(r for r in waived.results if r.rule_id=='B_WORK_TIME')
        self.assertEqual(rule.status,Status.NOT_APPLICABLE)
        self.assertIn('TẠM TẮT',rule.note);self.assertNotIn('B_WORK_TIME',waived.hard_pending)

    def test_pausing_nonshift_hours_keeps_shift_rest_and_transition_checks(self):
        data,codes=self.example();codes[1,date(2028,1,1)]='3';codes[1,date(2028,1,2)]='1'
        result=validate_working_time(replace(data,rules={**data.rules,'validate_nonshift_work_time':False}),codes)
        by={r.rule_id:r for r in result.results}
        self.assertEqual(by['B_WORK_TIME'].status,Status.NOT_APPLICABLE)
        self.assertEqual(by['B04'].status,Status.FAIL)
        self.assertEqual(by['B02'].status,Status.FAIL)

    def test_policy_revalidation_preserves_assignments_and_supports_reenable(self):
        _,original,mid=self.seed()
        self.service.request_batch(RequestBatch(revision=1,employee_ids=[7],from_date=date(2028,1,1),to_date=date(2028,1,1),code='DT'))
        with self.service.sessions.begin() as s:
            data,prefs=load_month(s,mid);codes=dict(original);codes[7,date(2028,1,1)]='DT';codes[10,date(2028,1,1)]='2'
            snap=snapshot(s,mid);old=save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR').id
            baseline=s.get(m.PlanningMonth,mid).baseline_version_id
        with self.assertRaises(Conflict):b.approve(self.service,mid,Approval(revision=2,actor='Leader'))
        change=set_work_time_enabled(self.service,False,2,[mid])
        self.assertEqual(change['revision'],3);self.assertEqual(len(change['revalidated_drafts']),1)
        with self.service.sessions() as s:
            new=s.get(m.BusinessSchedule,mid).v1_id
            self.assertEqual(codes_for(s,old),codes_for(s,new))
            self.assertEqual(s.get(m.PlanningMonth,mid).current_version_id,baseline)
            self.assertEqual(s.get(m.PlanningMonth,mid).baseline_version_id,baseline)
            olddata,_=deserialize(require(s,m.InputSnapshot,s.get(m.ScheduleVersion,old).snapshot_id).payload)
            self.assertNotIn('validate_nonshift_work_time',olddata.rules)
            self.assertTrue(b.validate_proposal(s,s.get(m.BusinessSchedule,mid),codes)['valid'])
        set_work_time_enabled(self.service,True,3,[mid])
        with self.assertRaises(Conflict):b.approve(self.service,mid,Approval(revision=4,actor='Leader'))
        set_work_time_enabled(self.service,False,4,[mid])
        self.assertIn('validation',b.approve(self.service,mid,Approval(revision=5,actor='Leader')))
