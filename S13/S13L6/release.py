"""Release controller for an Application Load Balancer with two target groups (blue = current, green = new).

  python release.py blue-green --env prod                  switch 100% to green after checks; instant switch back
  python release.py canary --env prod --bad-at 25          10% -> 25% -> 50% -> 100%, roll back when metrics break the SLO
Metrics come from CloudWatch in production; here a small simulator stands in (`--bad-at` makes green fail at that step).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass

import boto3

import aws_env  # noqa: F401

SLO = {"error_rate": 0.01, "p95_ms": 800}
CANARY_STEPS = [10, 25, 50, 100]


@dataclass
class Metrics:
    error_rate: float
    p95_ms: float

    def healthy(self) -> bool:
        return self.error_rate <= SLO["error_rate"] and self.p95_ms <= SLO["p95_ms"]


def set_weights(elbv2, listener_arn: str, blue_tg: str, green_tg: str, green_pct: int) -> None:
    elbv2.modify_listener(ListenerArn=listener_arn, DefaultActions=[{"Type": "forward", "ForwardConfig": {
        "TargetGroups": [{"TargetGroupArn": blue_tg, "Weight": 100 - green_pct}, {"TargetGroupArn": green_tg, "Weight": green_pct}],
        "TargetGroupStickinessConfig": {"Enabled": False}}}])


def weights(elbv2, listener_arn: str) -> dict[str, int]:
    action = elbv2.describe_listeners(ListenerArns=[listener_arn])["Listeners"][0]["DefaultActions"][0]
    return {tg["TargetGroupArn"].split("/")[-2]: tg["Weight"] for tg in action["ForwardConfig"]["TargetGroups"]}


def simulated_metrics(pct: int, bad_at: int | None) -> Metrics:
    if bad_at is not None and pct >= bad_at:
        return Metrics(error_rate=0.043, p95_ms=1240)        # e.g. the new version's DB query is slow under load
    return Metrics(error_rate=0.002, p95_ms=410)


def canary(elbv2, listener, blue, green, measure, log=print) -> bool:
    for pct in CANARY_STEPS:
        set_weights(elbv2, listener, blue, green, pct)
        m = measure(pct)
        log(f"green {pct:>3}%  errors {m.error_rate:.1%}  p95 {m.p95_ms:.0f} ms  -> {'OK' if m.healthy() else 'SLO BREACHED'}")
        if not m.healthy():
            set_weights(elbv2, listener, blue, green, 0)
            log("ROLLBACK: 100% back to blue")
            return False
    log("PROMOTED: green takes 100%")
    return True


def blue_green(elbv2, listener, blue, green, measure, log=print) -> bool:
    m = measure(0)                                           # tests against green's own test listener before the switch
    if not m.healthy():
        log("green failed pre-switch checks; nothing changed")
        return False
    set_weights(elbv2, listener, blue, green, 100)
    log("SWITCHED: 100% green (blue kept warm for instant rollback)")
    after = measure(100)
    if not after.healthy():
        set_weights(elbv2, listener, blue, green, 0)
        log("ROLLBACK: switched back to blue in one API call")
        return False
    return True


def lookup(env: str) -> tuple[str, str, str]:
    elbv2 = boto3.client("elbv2")
    lb = elbv2.describe_load_balancers(Names=[f"paddymaddy-{env}-alb"])["LoadBalancers"][0]["LoadBalancerArn"]
    listener = elbv2.describe_listeners(LoadBalancerArn=lb)["Listeners"][0]["ListenerArn"]
    tgs = {t["TargetGroupName"]: t["TargetGroupArn"]
           for t in elbv2.describe_target_groups(Names=[f"paddymaddy-{env}-blue", f"paddymaddy-{env}-green"])["TargetGroups"]}
    return listener, tgs[f"paddymaddy-{env}-blue"], tgs[f"paddymaddy-{env}-green"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["canary", "blue-green"])
    ap.add_argument("--env", default="prod")
    ap.add_argument("--bad-at", type=int, default=None)
    a = ap.parse_args()
    elbv2 = boto3.client("elbv2")
    listener, blue, green = lookup(a.env)
    run = canary if a.mode == "canary" else blue_green
    ok = run(elbv2, listener, blue, green, lambda pct: simulated_metrics(pct, a.bad_at))
    print("weights now:", weights(elbv2, listener))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
