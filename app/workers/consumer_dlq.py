import asyncio
import json
from typing import Dict, Any
import aio_pika
from app.services import rabbitmq

DLQ_QUEUE: str = "fila.notificacao.dlq.gabriel"

async def process_message(message: aio_pika.IncomingMessage) -> None:
    """
    Processa mensagens da Dead Letter Queue.

    Apenas loga as mensagens que falharam após todas as tentativas
    de processamento conforme especificado no desafio.

    Args:
        message (aio_pika.IncomingMessage): Mensagem recebida do RabbitMQ.
    """
    async with message.process():
        data: Dict[str, Any] = json.loads(message.body)
        trace_id: str = data["traceId"]
        print(f"[DLQ] Mensagem não processada: {trace_id}")

async def main() -> None:
    """
    Inicializa e executa o consumidor DLQ.

    Estabelece conexão com RabbitMQ, declara a fila e inicia o consumo de mensagens.
    """
    connection: aio_pika.RobustConnection = await aio_pika.connect_robust(rabbitmq.get_rabbit_url())
    channel: aio_pika.Channel = await connection.channel()
    queue: aio_pika.Queue = await channel.declare_queue(DLQ_QUEUE, durable=True)
    await queue.consume(process_message)
    await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
