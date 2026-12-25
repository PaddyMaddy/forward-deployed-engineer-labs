"""Plan the address space: pure Python (ipaddress), no cloud calls, easy to test.

10.20.0.0/16 split into /20 blocks: public (ALB, NAT), app (EC2 / containers), data (RDS), one of each per AZ.
"""
from __future__ import annotations

import ipaddress
from dataclasses import dataclass


@dataclass(frozen=True)
class SubnetPlan:
    tier: str          # public | app | data
    az: str
    cidr: str


def plan_subnets(vpc_cidr: str, azs: list[str], tiers=("public", "app", "data")) -> list[SubnetPlan]:
    blocks = list(ipaddress.ip_network(vpc_cidr).subnets(new_prefix=20))
    need = len(azs) * len(tiers)
    if need > len(blocks):
        raise ValueError(f"{vpc_cidr} has room for {len(blocks)} /20 subnets, {need} needed")
    plans, i = [], 0
    for tier in tiers:
        for az in azs:
            plans.append(SubnetPlan(tier, az, str(blocks[i])))
            i += 1
    return plans
