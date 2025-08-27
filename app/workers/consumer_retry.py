import asyncio
import random
import json
from typing import Dict, Any
import aio_pika
from app.services import status_store, rabbitmq
from app.models.schemas import NotificationStatus

RETRY_QUEUE: str = "fila.notificacao.retry.gabriel"
VALIDATION_QUEUE: str = "fila.notificacao.validacao.gabriel"
DLQ_QUEUE: str = "fila.notificacao.dlq.gabriel"

async def process_message(message: aio_pika.IncomingMessage) -> None:
    """
    Processa mensagens da fila de retry com simulação de falhas.

    Simula falha aleatória de 20%. Em caso de falha, envia para DLQ.
    Em caso de sucesso, envia para validation queue.

    Args:
        message (aio_pika.IncomingMessage): Mensagem recebida do RabbitMQ.
    """
    async with message.process():
        data: Dict[str, Any] = json.loads(message.body)
        trace_id: str = data["traceId"]

        await asyncio.sleep(3)

        if random.random() < 0.2:
            status_store.update_status(trace_id, NotificationStatus.FINAL_REPROCESSING_FAILED.value)
            await rabbitmq.publish_message(DLQ_QUEUE, data)
        else:
            status_store.update_status(trace_id, NotificationStatus.REPROCESSING_SUCCESS.value)
            await rabbitmq.publish_message(VALIDATION_QUEUE, data)

async def main() -> None:
    """
    Inicializa e executa o consumidor de retry.

    Estabelece conexão com RabbitMQ, declara a fila e inicia o consumo de mensagens.
    """
    connection: aio_pika.RobustConnection = await aio_pika.connect_robust(rabbitmq.get_rabbit_url())
    channel: aio_pika.Channel = await connection.channel()
    queue: aio_pika.Queue = await channel.declare_queue(RETRY_QUEUE, durable=True)
    await queue.consume(process_message)
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
