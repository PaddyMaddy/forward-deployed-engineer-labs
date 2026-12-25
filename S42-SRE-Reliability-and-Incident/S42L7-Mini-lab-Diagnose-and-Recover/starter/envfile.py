"""Read service.env (KEY=value lines, # comments) into a dict, the same way the container platform would."""
from pathlib import Path


def read_env(path: str | Path = "service.env") -> dict[str, str]:
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            k, _, v = line.partition("=")
            out[k.strip()] = v.strip()
    return out
