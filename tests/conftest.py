import pytest
import asyncio
from typing import Generator, Any
from unittest.mock import AsyncMock
from fastapi import FastAPI
from app.services import status_store


@pytest.fixture(autouse=True)
def clear_status_store() -> Generator[None, None, None]:
    """
    Fixture que limpa automaticamente o status store antes de cada teste.

    Garante isolamento entre testes resetando o armazenamento em memória.

    Yields:
        None: Controle volta para o teste, depois limpa novamente.
    """
    status_store._status_store.clear()
    yield
    status_store._status_store.clear()


@pytest.fixture
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """
    Cria um event loop para cada teste assíncrono.

    Garante execução adequada de testes async.

    Yields:
        asyncio.AbstractEventLoop: Loop de eventos para o teste.
    """
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_aio_pika_message() -> AsyncMock:
    """
    Fixture que fornece um mock de mensagem aio-pika para testes.

    Returns:
        AsyncMock: Objeto Message mockado com atributo body.
    """
    mock_message = AsyncMock()
    mock_message.body = b'{"test": "data"}'
    return mock_message


@pytest.fixture
def mock_rabbit_connection() -> AsyncMock:
    """
    Fixture que fornece um mock de conexão RabbitMQ para testes.

    Returns:
        AsyncMock: Objeto RobustConnection mockado.
    """
    mock_connection = AsyncMock()
    mock_connection.is_closed = False
    mock_channel = AsyncMock()
    mock_connection.channel.return_value = mock_channel
    return mock_connection


@pytest.fixture(scope="session")
def test_app() -> FastAPI:
    """
    Fixture que fornece a aplicação FastAPI para testes.

    Returns:
        FastAPI: Instância da aplicação para testes.
    """
    from app.main import app
    return app
