"""Dockerfile policy checks (the review rules, as tests). They read the files; no Docker needed."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
DOCKERFILE = (ROOT / "Dockerfile").read_text()
IGNORE = (ROOT / ".dockerignore").read_text().split()


def instructions(text):
    joined = re.sub(r"\\\n\s*", " ", text)                     # join continuation lines
    return [line.strip() for line in joined.splitlines() if line.strip() and not line.strip().startswith("#")]


def stages(text):
    return [i for i in instructions(text) if i.upper().startswith("FROM ")]


def test_multi_stage_with_pinned_slim_base():
    froms = stages(DOCKERFILE)
    assert len(froms) >= 2
    assert all(":latest" not in f and "-slim" in f for f in froms)


def test_runs_as_non_root_numeric_user_in_final_stage():
    final = DOCKERFILE.split("AS runtime", 1)[1]
    users = [i for i in instructions(final) if i.startswith("USER ")]
    assert users and users[-1] != "USER root" and users[-1].split()[1].isdigit()


def test_healthcheck_and_exec_form_cmd():
    ins = instructions(DOCKERFILE)
    assert any(i.startswith("HEALTHCHECK ") for i in ins)
    cmd = [i for i in ins if i.startswith("CMD ")][-1]
    assert cmd.startswith('CMD ["')                            # exec form: signals reach uvicorn, no shell


def test_dependencies_are_locked_and_cached_before_code_is_copied():
    ins = instructions(DOCKERFILE)
    sync = next(n for n, i in enumerate(ins) if "uv sync --locked" in i)
    copy_code = next(n for n, i in enumerate(ins) if i.startswith("COPY app"))
    assert sync < copy_code


def test_no_add_and_no_secrets_in_the_context():
    assert not any(i.startswith("ADD ") for i in instructions(DOCKERFILE))
    for must in (".git", ".env", ".venv", "tests/"):
        assert must in IGNORE


def test_naive_dockerfile_fails_the_same_rules():
    naive = (ROOT / "starter" / "Dockerfile").read_text() if (ROOT / "starter" / "Dockerfile").exists() else None
    if naive:
        assert len(stages(naive)) == 1 and ":latest" in stages(naive)[0] and not any(i.startswith("USER ") for i in instructions(naive))
