from a2a.helpers import (
    get_message_text,
    new_task_from_user_message,
    new_text_message,
    new_text_part,
)
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState

from perito_agent.agent import PeritoAgent




class PeritoAgentExecutor(AgentExecutor):
    """Perito Agent Executor."""

    def __init__(self) -> None:
        self.agent = PeritoAgent()

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """procesa la solicitud del usuario."""
        # 1. Collect a task from request context
        if context.current_task:
            task = context.current_task
        else:
            # 1.1 If there is no task, create one and add it event queue
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)

        # 2. Update task status in EventQueue using TaskUpdater class object
        task_updater = TaskUpdater(
            event_queue=event_queue, task_id=task.id, context_id=task.context_id
        )
        await task_updater.update_status(
            state=TaskState.TASK_STATE_WORKING,
            message=new_text_message('procesando peticion...'),
        )

        # 3. Collect user request from request content and invoke LLM agent to generate content
        
        query = get_message_text(context.message)
        try:
            respuesta = await self.agent.responder(query, thread_id=task.context_id)

            # Respuesta del perito como artifact, marcado como completo (last_chunk=True)
            await task_updater.add_artifact(
                parts=[new_text_part(text=respuesta, media_type="text/plain")],
                name="respuesta_perito",
                last_chunk=True,
            )
            # Cerrar la tarea sin mensaje: así la respuesta final es el artifact
            await task_updater.complete()
        except Exception as e:
            print("Error en el perito:", e)
            await task_updater.update_status(
                state=TaskState.TASK_STATE_FAILED,
                message=new_text_message("Error: no se ha podido procesar la petición"),
            )

    async def cancel(
    self,
    context: RequestContext,
    event_queue: EventQueue,
    ) -> None:
        pass
            