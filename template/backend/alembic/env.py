from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

import __PACKAGE_NAME__.db.models  # noqa: F401 - register ORM models on Base.metadata
from __PACKAGE_NAME__.config import get_settings
from __PACKAGE_NAME__.db.base import Base
from __PACKAGE_NAME__.db.session import ensure_sqlite_parent_dir

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def _get_sync_url() -> str:
    return get_settings().sync_database_url


def run_migrations_offline() -> None:
    url = _get_sync_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        render_as_batch=url.startswith("sqlite"),
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    url = _get_sync_url()
    ensure_sqlite_parent_dir(url)
    connectable = create_engine(url, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            render_as_batch=connection.dialect.name == "sqlite",
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
