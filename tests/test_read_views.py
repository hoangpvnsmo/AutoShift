"""Historical reads, live overlays, batch accounting and HTTP artifact lifetime."""
from datetime import date
from io import BytesIO
from uuid import uuid4
from unittest.mock import patch
from sqlalchemy import event
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from tests.test_v50 import DBCase,seed_month,fixture
from tests.test_admin_support import admin_fixture
from autoshift5 import models as m,business as b,admin_support as support
from autoshift5.api import create_app
from autoshift5.repository import snapshot,load_month
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.business_api import Approval
from autoshift5.overtime import annual_report
from autoshift5.reporting import export_version
from autoshift5.domain import deserialize,serialize


class ReadViewTests(DBCase):
    def test_monthly_weekend_metrics_keep_imported_history_without_previous_plan(self):
        from datetime import timedelta
        data,codes=fixture(2028,10)  # Sunday 1 October; Saturday is in September.
        known={**data.previous,**codes};sundays=[date(2028,10,d) for d in (1,8,15,22,29)]
        actual=b.metrics(data,codes,{})
        for e in data.employees:
            expected=sum(known[e.id,sun-timedelta(days=1)]=='OFF' and known[e.id,sun]=='OFF'
                and known[e.id,sun+timedelta(days=1)]!='1' for sun in sundays)
            self.assertEqual(actual[e.id]['full_weekends'],expected)
            self.assertEqual(actual[e.id]['full_weekends_pending'],0)

    def test_annual_comparison_does_not_group_partial_shift_participation_with_full_month(self):
        from dataclasses import replace
        data,codes=fixture()
        data=replace(data,rules={**data.rules,'staff_changes':{'7':[{'from':'2028-01-31','group':'ADMIN','is_leader':False,'allowed_shifts':[2]}]}})
        validate_month(data,codes)
        with self.service.sessions.begin() as s:seed_month(s,data,codes)
        with TestClient(create_app(self.path,start_workers=False)) as client:report=client.get('/api/business/years/2028').json()
        rows={row['employee_id']:row for row in report['employees']}
        self.assertEqual(rows[7]['participation'],dict(shift_days=30,admin_days=1))
        self.assertEqual(rows[8]['participation'],dict(shift_days=31,admin_days=0))
        self.assertNotEqual(rows[7]['comparison_group'],rows[8]['comparison_group'])

    def test_invalid_current_inputs_do_not_prevent_historical_calendar_or_export(self):
        _,_,mid=self.seed()
        with self.service.sessions.begin() as s:
            vid=s.get(m.PlanningMonth,mid).baseline_version_id
            s.add(m.Request(id=str(uuid4()),employee_id=1,day=date(2028,1,1),code='2',reason='Current invalid permission',status='APPROVED',revision=1))
            s.add(m.Preference(employee_id=1,day=date(2028,1,1),kind='PREFER_OFF',weight=1))
        with self.service.sessions() as s:
            with self.assertRaises(ValueError):load_month(s,mid)
        historical=self.service.calendar(mid,vid)
        self.assertEqual(historical['validation_scope'],'SNAPSHOT')
        self.assertEqual(historical['preferences'],[])
        self.assertEqual(historical['requests_scope'],'CURRENT_INPUT_OVERLAY')
        self.assertEqual(len(historical['requests']),1)
        current=self.service.calendar(mid,input_only=True)
        self.assertEqual(len(current['preferences']),1);self.assertIsNone(current['version'])
        path=export_version(self.service,vid,self.tmp.name)
        self.assertTrue(path.exists())

    def test_historical_business_exports_do_not_overlay_revoked_admin_rights(self):
        data,codes=admin_fixture(support=True)
        with self.service.sessions.begin() as s:
            mid=seed_month(s,data,codes)
            vid=save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR').id
        b.approve(self.service,mid,Approval(revision=1,actor='Leader'))
        support.save_default(self.service,19,support.DefaultInput(revision=2,allowed=False))
        with self.service.sessions() as s:
            row=s.get(m.BusinessSchedule,mid)
            old,prefs,_,snap=b.frame(s,row,'V1',live=False)
            self.assertEqual(serialize(old,prefs),serialize(*deserialize(snap.payload)))
        with patch('autoshift5.downloads.DIRECTORY',self.path.parent/'http'),TestClient(create_app(self.path,start_workers=False)) as c:
            before=c.get(f'/api/business/months/{mid}?kind=V1').json()
            live=c.get(f'/api/business/months/{mid}?kind=V2').json()
            self.assertEqual(before['calendar']['validation_scope'],'SNAPSHOT')
            self.assertEqual(before['calendar']['validation']['errors'],0)
            self.assertGreater(live['calendar']['validation']['errors'],0)
            response=c.get(f'/api/business/months/{mid}/export?kind=V1')
            self.assertEqual(response.status_code,200,response.content[:200])
            wb=load_workbook(BytesIO(response.content));self.assertIn('Schedule',wb.sheetnames);wb.close()
            self.assertEqual(list((self.path.parent/'http').glob('*.xlsx')),[])
        self.assertTrue(export_version(self.service,vid,self.path.parent/'durable').exists())

    def test_year_metrics_are_explicitly_lazy_and_not_filled_with_zero(self):
        _,_,mid=self.seed()
        with TestClient(create_app(self.path,start_workers=False)) as c:
            base=c.get(f'/api/business/months/{mid}?kind=V0').json()
            self.assertFalse(base['year_metrics_loaded'])
            self.assertNotIn('forecast_credit',next(iter(base['metrics'].values())))
            full=c.get(f'/api/business/months/{mid}?kind=V0&include_year=true').json()
            self.assertTrue(full['year_metrics_loaded'])
            self.assertGreater(next(iter(full['metrics'].values()))['forecast_credit'],0)

    def test_annual_credit_queries_do_not_grow_with_number_of_months(self):
        self.seed()
        def measured():
            statements=[]
            def record(*args):statements.append(args[2])
            event.listen(self.engine,'before_cursor_execute',record)
            try:
                with self.service.sessions() as s:result=annual_report(s,2028)
            finally:event.remove(self.engine,'before_cursor_execute',record)
            return len(statements),result
        small,_=measured()
        with self.service.sessions.begin() as s:
            for n in range(2,13):seed_month(s,*fixture(2028,n))
        large,result=measured()
        self.assertEqual(len(result['sources']),12)
        self.assertLessEqual(large,small+1,(small,large))
