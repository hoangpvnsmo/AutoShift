from datetime import date
from sqlalchemy import select
from tests.test_v50 import DBCase
from autoshift5 import models as m,business as b
from autoshift5.repository import snapshot, load_month, codes_for
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.business_api import Approval,Swap
from autoshift5.domain import Conflict


class DirectSwapTests(DBCase):
    def prepare(self):
        data,codes,mid=self.seed()
        with self.service.sessions.begin() as s:
            snap=snapshot(s,mid);save_version(s,mid,snap,codes,validate_month(data,codes).to_dict(),source='REPAIR')
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        return codes,mid

    def test_direct_changes_do_not_require_manual_identity_reason_or_consent(self):
        before,mid=self.prepare()
        edits=[dict(employee_id=7,day='2028-01-01',code='OFF'),dict(employee_id=10,day='2028-01-01',code='2')]
        p=Swap(revision=2,operational_revision=1,direct_edit=True,edits=edits)
        partial=Swap(revision=2,operational_revision=1,direct_edit=True,edits=edits[:1])
        self.assertFalse(b.swap(self.service,mid,partial)['validation']['valid'])
        with self.assertRaises(Conflict):b.swap(self.service,mid,partial,True)
        self.assertTrue(b.swap(self.service,mid,p)['validation']['valid'])
        b.swap(self.service,mid,p,True)
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule,mid)
            self.assertEqual(codes_for(s,row.v1_id),before)
            self.assertEqual(codes_for(s,row.v0_id),before)
            self.assertNotEqual(b.operational_codes(s,mid),before)
            log=s.scalar(select(m.SwapLog))
            self.assertEqual(log.reason,'');self.assertEqual(log.consent,[])
            self.assertEqual(log.actor,'Nội bộ (chưa xác thực)')
        with self.assertRaises(Conflict):b.swap(self.service,mid,p,True)

    def test_direct_edit_still_rejects_six_consecutive_shifts_with_correct_staffing(self):
        before,mid=self.prepare()
        edits=[dict(employee_id=i,day=f'2028-01-{day:02}',code='2' if i==7 else 'OFF') for day in (4,5,6) for i in (7,10)]
        p=Swap(revision=2,operational_revision=1,direct_edit=True,edits=edits)
        result=b.swap(self.service,mid,p)['validation']
        self.assertFalse(result['valid'])
        self.assertTrue(any(f['rule_id']=='B03' for f in result['findings']))
        self.assertTrue(all(c['actual_value']==c['required_value'] for row in result['checks'][:3] for c in row['cells']))
        with self.assertRaises(Conflict):b.swap(self.service,mid,p,True)
        with self.service.sessions() as s:self.assertEqual(b.operational_codes(s,mid),before)
