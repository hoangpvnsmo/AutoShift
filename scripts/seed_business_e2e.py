"""Create a new isolated browser fixture; never read or modify the live DB."""
from pathlib import Path
from uuid import uuid4
from tests.test_v50 import fixture, seed_month
from autoshift5.db import make_engine, initialize
from autoshift5.services import Service
from autoshift5.repository import snapshot
from autoshift5.version_service import save_version
from autoshift5.validation import validate_month


def main():
    path = Path('artifacts/business_upgrade') / ('e2e_reopen_' + uuid4().hex + '.db')
    engine = make_engine(path)
    initialize(engine)
    service = Service(engine)
    data, codes = fixture()
    with service.sessions.begin() as s:
        mid = seed_month(s, data, codes)
        save_version(s, mid, snapshot(s, mid), codes, validate_month(data, codes).to_dict(), source='REPAIR')
    engine.dispose()
    Path('artifacts/business_upgrade/e2e-db-path.txt').write_text(str(path.resolve()))
    print(path)


if __name__ == '__main__':
    main()
