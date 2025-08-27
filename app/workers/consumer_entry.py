import asyncio
import random
import json
from typing import Dict, Any
import aio_pika
from app.services import status_store, rabbitmq
from app.models.schemas import NotificationStatus

QUEUE_NAME: str = "fila.notificacao.entrada.gabriel"
RETRY_QUEUE: str = "fila.notificacao.retry.gabriel"
VALIDATION_QUEUE: str = "fila.notificacao.validacao.gabriel"

async def process_message(message: aio_pika.IncomingMessage) -> None:
    """
    Processa mensagens da fila de entrada com simulação de falhas.

    Simula falha aleatória de 10-15%. Em caso de falha, envia para retry queue.
    Em caso de sucesso, simula processamento e envia para validation queue.

    Args:
        message (aio_pika.IncomingMessage): Mensagem recebida do RabbitMQ.
    """
    async with message.process():
        data: Dict[str, Any] = json.loads(message.body)
        trace_id: str = data["traceId"]

        if random.random() < 0.15:
            status_store.update_status(trace_id, NotificationStatus.INITIAL_PROCESSING_FAILED.value)
            await rabbitmq.publish_message(RETRY_QUEUE, data)
            return

        await asyncio.sleep(random.uniform(1, 1.5))
        status_store.update_status(trace_id, NotificationStatus.PROCESSED_INTERMEDIATE.value)
        await rabbitmq.publish_message(VALIDATION_QUEUE, data)

async def main() -> None:
    """
    Inicializa e executa o consumidor de entrada.

    Estabelece conexão com RabbitMQ, declara a fila e inicia o consumo de mensagens.
    """
    connection: aio_pika.RobustConnection = await aio_pika.connect_robust(rabbitmq.get_rabbit_url())
    channel: aio_pika.Channel = await connection.channel()
    queue: aio_pika.Queue = await channel.declare_queue(QUEUE_NAME, durable=True)
    await queue.consume(process_message)
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
