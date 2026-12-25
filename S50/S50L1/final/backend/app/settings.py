import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./support.db")        # PostgreSQL in compose / AWS
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")     # "fakeredis://" = in-process stand-in for a quick try
AUTO_REFUND_LIMIT_USD = int(os.getenv("AUTO_REFUND_LIMIT_USD", "100"))
STREAM_WORKFLOWS, STREAM_HANDOFF, GROUP = "support:workflows", "support:handoff", "automation"
