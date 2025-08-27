"""
Serviço de gerenciamento de conexão e publicação de mensagens no RabbitMQ.

Este módulo fornece funções para estabelecer conexões robustas com RabbitMQ,
manter o canal de comunicação ativo e publicar mensagens nas filas conforme
os requisitos do desafio.
"""

import aio_pika
import json
import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()

_connection: Optional[aio_pika.RobustConnection] = None
_channel: Optional[aio_pika.Channel] = None

def get_rabbit_url() -> str:
    """
    Obtém a URL de conexão com RabbitMQ das variáveis de ambiente.

    Returns:
        str: URL de conexão AMQP para RabbitMQ.

    Raises:
        ValueError: Se a variável RABBIT_URL não estiver definida.
    """
    rabbit_url: Optional[str] = os.getenv("RABBIT_URL")
    if not rabbit_url:
        raise ValueError("RABBIT_URL deve ser definida no arquivo .env")
    return rabbit_url

async def get_channel() -> aio_pika.Channel:
    """
    Obtém ou cria um canal de comunicação RabbitMQ reutilizável.

    Mantém uma conexão robusta e canal global para reutilização,
    reconectando automaticamente se a conexão for perdida.

    Returns:
        aio_pika.Channel: Canal ativo para operações RabbitMQ.
    """
    global _connection, _channel
    if not _connection or _connection.is_closed:
        _connection = await aio_pika.connect_robust(get_rabbit_url())
        _channel = await _connection.channel()
    return _channel

async def publish_message(queue_name: str, message: Dict[str, Any]) -> None:
    """
    Publica uma mensagem em uma fila RabbitMQ específica.

    Declara a fila como durável e publica a mensagem serializada em JSON.
    Esta é a função crítica testada nos testes unitários conforme o desafio.

    Args:
        queue_name (str): Nome da fila de destino.
        message (Dict[str, Any]): Dicionário com os dados da mensagem.

    Raises:
        Exception: Erros de conexão ou publicação são propagados.
    """
    channel: aio_pika.Channel = await get_channel()
    queue: aio_pika.Queue = await channel.declare_queue(queue_name, durable=True)
    await channel.default_exchange.publish(
        aio_pika.Message(body=json.dumps(message).encode()),
        routing_key=queue_name,
    )
