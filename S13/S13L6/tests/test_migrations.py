from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import OperationalError

from app_versions import V1, V2, V3


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/t.db")
    c = Config(str(Path(__file__).parent.parent / "alembic.ini"))       # works from any folder
    return c, create_engine(f"sqlite:///{tmp_path}/t.db")


def cols(engine):
    return [c["name"] for c in inspect(engine).get_columns("tickets")]


def test_expand_keeps_v1_working_and_backfills(cfg):
    c, engine = cfg
    command.upgrade(c, "0001")
    with engine.begin() as conn:
        V1().add(conn, "INC0010001", "VPN drops")
    command.upgrade(c, "0002")                                    # EXPAND
    assert cols(engine) == ["id", "number", "short_desc", "summary"]
    with engine.begin() as conn:
        V1().add(conn, "INC0010002", "Printer offline")           # old pods still running during the canary
        V2().add(conn, "INC0010003", "Battery swelling")          # new pods
        assert V2().read(conn, "INC0010001") == "VPN drops"       # backfilled
        assert V2().read(conn, "INC0010002") == "Printer offline" # fallback to short_desc
        assert V1().read(conn, "INC0010003") == "Battery swelling"


def test_contract_breaks_v1_which_is_why_it_ships_later(cfg):
    c, engine = cfg
    command.upgrade(c, "0002")
    with engine.begin() as conn:
        V1().add(conn, "INC0010001", "VPN drops")
    command.upgrade(c, "head")                                    # CONTRACT
    assert cols(engine) == ["id", "number", "summary"]
    with engine.begin() as conn:
        assert V3().read(conn, "INC0010001") == "VPN drops"
    with pytest.raises(OperationalError, match="short_desc"), engine.begin() as conn:
        V1().add(conn, "INC0010009", "too late")


def test_every_migration_downgrades_cleanly(cfg):
    c, engine = cfg
    command.upgrade(c, "head")
    command.downgrade(c, "0001")
    assert cols(engine) == ["id", "number", "short_desc"]
    command.upgrade(c, "head")
    assert cols(engine) == ["id", "number", "summary"]
