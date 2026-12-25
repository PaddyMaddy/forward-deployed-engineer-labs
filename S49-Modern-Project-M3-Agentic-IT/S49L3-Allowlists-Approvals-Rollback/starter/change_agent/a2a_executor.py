"""Our own bridge from a Microsoft Agent Framework agent to the A2A server SDK (a2a-sdk AgentExecutor).

For each A2A request: create the task, mark it working, run the agent on the user's text, publish the answer as an
artifact named "change-request", and complete the task with the same answer as the agent's message. Any exception
fails the task with the error text, so the calling agent always gets a final state.
"""
from __future__ import annotations

from a2a.helpers import new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events.event_queue_v2 import EventQueue
from a2a.server.tasks.task_updater import TaskUpdater


class AgentFrameworkExecutor(AgentExecutor):
    def __init__(self, agent):
        self.agent = agent              # any agent_framework Agent: agent.run(text) -> response with .text

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task or new_task_from_user_message(context.message)
        if context.current_task is None:
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()
        try:
            response = await self.agent.run(context.get_user_input())
        except Exception as e:  # noqa: BLE001
            await updater.failed(updater.new_agent_message([new_text_part(f"change agent error: {e}")]))
            return
        await updater.add_artifact([new_text_part(response.text)], name="change-request")
        await updater.complete(updater.new_agent_message([new_text_part(response.text)]))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task
        if task is not None:
            await TaskUpdater(event_queue, task.id, task.context_id).cancel()
