"""Create an isolated frozen V0 fixture for browser testing REPLAN."""
from pathlib import Path
from uuid import uuid4
from tests.test_v50 import fixture,seed_month
from autoshift5 import models as m
from autoshift5.db import make_engine,initialize
from autoshift5.services import Service

path=Path('artifacts')/('replan_e2e_'+uuid4().hex+'.db')
engine=make_engine(path);initialize(engine);service=Service(engine)
with service.sessions.begin() as s:
    plan=m.AnnualPlan(year=2028,name='REPLAN browser fixture',status='PLANNED',baseline_frozen=True);s.add(plan);s.flush()
    data,codes=fixture(2028,12);seed_month(s,data,codes,plan_id=plan.id)
engine.dispose();Path('artifacts/replan-e2e-db.txt').write_text(str(path.resolve()));print(path)
