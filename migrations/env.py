from alembic import context
from autoshift5.db import make_engine, DEFAULT_DB
from autoshift5.models import Base

config = context.config
target_metadata = Base.metadata
if context.is_offline_mode():
    context.configure(url=config.get_main_option('sqlalchemy.url'), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = make_engine(config.attributes.get('db_path', DEFAULT_DB))
    try:
        with engine.connect() as connection:
            # SQLite table rebuilds require this before BEGIN. Only this private
            # maintenance connection disables FK enforcement; validate before commit.
            raw=connection.connection.driver_connection
            raw.execute('PRAGMA foreign_keys=OFF')
            try:
                context.configure(connection=connection,target_metadata=target_metadata,
                    render_as_batch=True,transactional_ddl=True)
                with context.begin_transaction():
                    context.run_migrations()
                    errors=connection.exec_driver_sql('PRAGMA foreign_key_check').fetchall()
                    if errors:raise RuntimeError('Migration would leave foreign-key violations: '+str(errors))
            finally:
                if connection.in_transaction():connection.rollback()
                raw.execute('PRAGMA foreign_keys=ON')
    finally:
        engine.dispose()
