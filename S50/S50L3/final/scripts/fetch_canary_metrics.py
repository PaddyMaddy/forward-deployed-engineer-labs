"""Pull baseline vs canary numbers for the last 10 minutes from CloudWatch (needs AWS credentials) and print canary.json."""
import json
from datetime import datetime, timedelta, timezone

import boto3

cw = boto3.client("cloudwatch")
end = datetime.now(timezone.utc)
start = end - timedelta(minutes=10)
LB = "app/support-alb/REPLACE"           # aws_lb.main.arn_suffix
TG = {"baseline": "targetgroup/support-blue/REPLACE", "canary": "targetgroup/support-green/REPLACE"}


def q(metric, tg, stat):
    r = cw.get_metric_statistics(Namespace="AWS/ApplicationELB", MetricName=metric, StartTime=start, EndTime=end, Period=600,
                                 Dimensions=[{"Name": "LoadBalancer", "Value": LB}, {"Name": "TargetGroup", "Value": tg}],
                                 **({"ExtendedStatistics": [stat]} if stat.startswith("p") else {"Statistics": [stat]}))
    p = r["Datapoints"][0] if r["Datapoints"] else {}
    return p.get("ExtendedStatistics", {}).get(stat, 0) if stat.startswith("p") else p.get(stat, 0)


def handoff_rate(revision):
    r = cw.get_metric_statistics(Namespace="Support", MetricName="HandoffRate", StartTime=start, EndTime=end, Period=600,
                                 Dimensions=[{"Name": "Revision", "Value": revision}], Statistics=["Average"])
    return r["Datapoints"][0]["Average"] if r["Datapoints"] else 0.0


print(json.dumps({k: {"requests": int(q("RequestCount", tg, "Sum")), "errors": int(q("HTTPCode_Target_5XX_Count", tg, "Sum")),
                      "p95_ms": round(q("TargetResponseTime", tg, "p95") * 1000), "handoff_rate": handoff_rate(k)} for k, tg in TG.items()}))
