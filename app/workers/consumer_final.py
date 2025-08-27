import asyncio
import random
import json
from typing import Dict, Any
import aio_pika
from app.services import status_store, rabbitmq
from app.models.schemas import NotificationStatus

VALIDATION_QUEUE: str = "fila.notificacao.validacao.gabriel"
DLQ_QUEUE: str = "fila.notificacao.dlq.gabriel"

async def process_message(message: aio_pika.IncomingMessage) -> None:
    """
    Processa mensagens da fila de validação/envio final.

    Simula envio real baseado no tipoNotificacao com falha aleatória de 5%.
    Em caso de falha, envia para DLQ. Em caso de sucesso, marca como enviado.

    Args:
        message (aio_pika.IncomingMessage): Mensagem recebida do RabbitMQ.
    """
    async with message.process():
        data: Dict[str, Any] = json.loads(message.body)
        trace_id: str = data["traceId"]

        await asyncio.sleep(random.uniform(0.5, 1))

        if random.random() < 0.05:
            status_store.update_status(trace_id, NotificationStatus.FINAL_SEND_FAILED.value)
            await rabbitmq.publish_message(DLQ_QUEUE, data)
        else:
            status_store.update_status(trace_id, NotificationStatus.SENT_SUCCESS.value)

async def main() -> None:
    """
    Inicializa e executa o consumidor final de validação/envio.

    Estabelece conexão com RabbitMQ, declara a fila e inicia o consumo de mensagens.
    """
    connection: aio_pika.RobustConnection = await aio_pika.connect_robust(rabbitmq.get_rabbit_url())
    channel: aio_pika.Channel = await connection.channel()
    queue: aio_pika.Queue = await channel.declare_queue(VALIDATION_QUEUE, durable=True)
    await queue.consume(process_message)
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
