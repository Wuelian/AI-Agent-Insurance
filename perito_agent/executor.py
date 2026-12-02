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
from perito_agent.schemas import Siniestro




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
            siniestro =  Siniestro.model_validate_json(query)  
       
            result = await self.agent.valorar(siniestro = siniestro)
            
            # 4. Add generated response as an artifact to EventQueue
            await task_updater.add_artifact(parts=[new_text_part(text=result.model_dump_json(indent=2), media_type='application/json')])
            print('Result: ', result)

            # 5. Update task status to completed
            await task_updater.update_status(
                state=TaskState.TASK_STATE_COMPLETED,
                message=new_text_message('Peticion completada!'),
            )
        except Exception as e:
            # 6. Update task status to failed in case of any exception
            await task_updater.update_status(
                state=TaskState.TASK_STATE_FAILED,
                message=new_text_message(f'Error: siniestro invalido o error en la valoración'),
            )
    async def cancel(
    self,
    context: RequestContext,
    event_queue: EventQueue,
    ) -> None:
        pass
            