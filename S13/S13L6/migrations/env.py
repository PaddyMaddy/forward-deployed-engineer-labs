"""Alembic environment: URL from DATABASE_URL when set (CI, containers), else alembic.ini."""
import os

from alembic import context
from sqlalchemy import engine_from_config, pool

config = context.config
if os.getenv("DATABASE_URL"):
    config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
if config.config_file_name and config.get_section("loggers"):
    from logging.config import fileConfig
    fileConfig(config.config_file_name)


def run_migrations_online() -> None:
    engine = engine_from_config(config.get_section(config.config_ini_section, {}), prefix="sqlalchemy.", poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=None, render_as_batch=True)   # batch mode: ALTERs work on SQLite too
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
