"""Create an isolated April/May/June fixture with five ADMIN, never the live DB."""
from pathlib import Path
from uuid import uuid4
from tests.test_admin_support import admin_fixture
from tests.test_v50 import seed_month
from autoshift5.db import make_engine,initialize
from autoshift5.services import Service
from autoshift5.repository import snapshot
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month
from autoshift5.business import approve
from autoshift5.business_api import Approval


def main():
    path=Path('artifacts/business_upgrade')/('admin_support_e2e_'+uuid4().hex+'.db')
    engine=make_engine(path);initialize(engine);service=Service(engine)
    with service.sessions.begin() as s:
        for number in (4,5,6):
            data,codes=admin_fixture(month=number,support=True);mid=seed_month(s,data,codes)
            if number==4:
                first=mid;save_version(s,mid,snapshot(s,mid),codes,validate_month(data,codes).to_dict(),source='REPAIR')
    approve(service,first,Approval(revision=1,actor='Synthetic approver'))
    engine.dispose()
    Path('artifacts/business_upgrade/admin-support-e2e-db.txt').write_text(str(path.resolve()),encoding='utf-8')
    print(path)


if __name__=='__main__':main()
