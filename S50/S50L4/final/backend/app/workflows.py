"""Workflow triggers on Redis Streams: the API publishes an event, a worker in consumer group 'automation' handles it,
writes the outcome into the conversation and acknowledges it (XACK). Unacknowledged events can be re-claimed (XAUTOCLAIM)."""
from __future__ import annotations

import json
from datetime import date

from sqlalchemy.orm import Session

from opentelemetry.trace import SpanKind

from . import telemetry
from .db import Conversation, Message, Order
from .settings import AUTO_REFUND_LIMIT_USD, GROUP, STREAM_WORKFLOWS


def publish(r, kind: str, conversation_id: int, **data) -> str:
    with telemetry.tracer().start_as_current_span(f"{STREAM_WORKFLOWS} publish", kind=SpanKind.PRODUCER) as span:
        span.set_attributes({"messaging.system": "redis", "messaging.destination.name": STREAM_WORKFLOWS,
                             "messaging.operation.type": "send", "app.workflow": kind})
        fields = telemetry.inject({"kind": kind, "conversation_id": str(conversation_id), "data": json.dumps(data)})
        return r.xadd(STREAM_WORKFLOWS, fields)


def ensure_group(r) -> None:
    try:
        r.xgroup_create(STREAM_WORKFLOWS, GROUP, id="0", mkstream=True)
    except Exception as e:                       # BUSYGROUP: already exists
        if "BUSYGROUP" not in str(e):
            raise


def handle(s: Session, kind: str, conv: Conversation, data: dict, today: date) -> str:
    order = s.get(Order, data.get("order_id", "")) if data.get("order_id") else None
    if kind in ("refund", "change_address") and (order is None or order.customer_email != conv.customer_email):
        return f"I couldn't find order {data.get('order_id')} on your account."
    if kind == "refund":
        if order.status == "refunded":
            return f"Order {order.id} has already been refunded."
        if order.status != "delivered":
            return f"Order {order.id} has not been delivered yet, so it can't be refunded. You can cancel it instead."
        if (today - order.delivered_on).days > 30:
            return f"Order {order.id} is outside the 30-day return window."
        if order.amount_usd <= AUTO_REFUND_LIMIT_USD:
            order.status = "refunded"
            return f"Refund of ${order.amount_usd:,} for {order.id} approved. It reaches your original payment method in 5 to 7 business days."
        conv.status = "handoff"
        return f"Refund for {order.id} (${order.amount_usd:,}) needs a quick check by our team. An agent will take over this chat."
    if kind == "cancel_subscription":
        return "Your PaddyMaddy Plus subscription is set to cancel at the end of the paid period. Benefits stay active until then."
    if kind == "change_address":
        if order.status != "processing":
            return f"Order {order.id} has already shipped, so the address can't be changed here. An agent will help."
        return f"You can now update the delivery address of {order.id} in My Orders until it ships."
    return "Done."


def process_once(r, engine, consumer: str = "worker-1", today: date | None = None, block_ms: int | None = None) -> int:
    ensure_group(r)
    batch = r.xreadgroup(GROUP, consumer, {STREAM_WORKFLOWS: ">"}, count=10, block=block_ms)
    n = 0
    for _, entries in batch or []:
        for msg_id, f in entries:
            fields = {(k.decode() if isinstance(k, bytes) else k): (v.decode() if isinstance(v, bytes) else v) for k, v in f.items()}
            with telemetry.tracer().start_as_current_span(f"{STREAM_WORKFLOWS} process", context=telemetry.extract(fields),
                                                          kind=SpanKind.CONSUMER) as span, Session(engine) as s:
                span.set_attributes({"messaging.system": "redis", "messaging.destination.name": STREAM_WORKFLOWS,
                                     "messaging.operation.type": "process", "messaging.consumer.group.name": GROUP,
                                     "app.workflow": fields["kind"]})
                conv = s.get(Conversation, int(fields["conversation_id"]))
                text = handle(s, fields["kind"], conv, json.loads(fields["data"]), today or date.today())
                span.set_attribute("app.outcome", text.split(" ")[0])
                s.add(Message(conversation=conv, role="bot", text=text, meta={"workflow": fields["kind"]}))
                s.commit()
            r.xack(STREAM_WORKFLOWS, GROUP, msg_id)
            n += 1
    return n
