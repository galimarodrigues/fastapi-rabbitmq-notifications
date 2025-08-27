import pytest
import json
from typing import Dict, Any
from unittest.mock import AsyncMock, patch, MagicMock
from app.workers import consumer_entry, consumer_retry, consumer_final, consumer_dlq
from app.models.schemas import NotificationStatus


class AsyncContextManagerMock:
    """Mock para contexto assíncrono das mensagens RabbitMQ."""

    async def __aenter__(self) -> 'AsyncContextManagerMock':
        """Entrada do contexto assíncrono."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Saída do contexto assíncrono."""
        return None


class TestConsumers:
    """Classe de testes simplificados para consumidores do pipeline."""

    @pytest.fixture
    def sample_message(self) -> Dict[str, str]:
        """
        Mensagem padrão para testes dos consumidores.

        Returns:
            Dict[str, str]: Dados de mensagem de exemplo com todos os campos necessários.
        """
        return {
            "traceId": "test-trace-123",
            "mensagemId": "test-msg-456",
            "conteudoMensagem": "Conteúdo teste",
            "tipoNotificacao": "EMAIL"
        }

    @pytest.fixture
    def mock_incoming_message(self, sample_message: Dict[str, str]) -> AsyncMock:
        """
        Mock de mensagem RabbitMQ para testes.

        Args:
            sample_message: Dados da mensagem de exemplo.

        Returns:
            AsyncMock: Objeto IncomingMessage mockado com dados de teste.
        """
        message = AsyncMock()
        message.body = json.dumps(sample_message).encode()
        message.process = MagicMock(return_value=AsyncContextManagerMock())
        return message

    @pytest.mark.asyncio
    async def test_entry_consumer_success(self, mock_incoming_message: AsyncMock, sample_message: Dict[str, str]) -> None:
        """
        Testa processamento bem-sucedido no consumidor de entrada.

        O consumidor deve processar com sucesso e enviar para fila de validação.

        Args:
            mock_incoming_message: Mensagem RabbitMQ mockada.
            sample_message: Dados da mensagem de exemplo.
        """
        with patch('random.random', return_value=0.5), \
             patch('asyncio.sleep'), \
             patch('app.services.status_store.update_status') as mock_update, \
             patch('app.services.rabbitmq.publish_message') as mock_publish:

            await consumer_entry.process_message(mock_incoming_message)

            mock_update.assert_called_once_with(
                "test-trace-123",
                NotificationStatus.PROCESSED_INTERMEDIATE.value
            )
            mock_publish.assert_called_once_with(
                consumer_entry.VALIDATION_QUEUE,
                sample_message
            )

    @pytest.mark.asyncio
    async def test_entry_consumer_failure(self, mock_incoming_message: AsyncMock, sample_message: Dict[str, str]) -> None:
        """
        Testa tratamento de falha no consumidor de entrada.

        O consumidor deve tratar falhas e enviar para fila de retry.

        Args:
            mock_incoming_message: Mensagem RabbitMQ mockada.
            sample_message: Dados da mensagem de exemplo.
        """
        with patch('random.random', return_value=0.1), \
             patch('app.services.status_store.update_status') as mock_update, \
             patch('app.services.rabbitmq.publish_message') as mock_publish:

            await consumer_entry.process_message(mock_incoming_message)

            mock_update.assert_called_once_with(
                "test-trace-123",
                NotificationStatus.INITIAL_PROCESSING_FAILED.value
            )
            mock_publish.assert_called_once_with(
                consumer_entry.RETRY_QUEUE,
                sample_message
            )

    @pytest.mark.asyncio
    async def test_retry_consumer_success(self, mock_incoming_message: AsyncMock, sample_message: Dict[str, str]) -> None:
        """
        Testa reprocessamento bem-sucedido no consumidor de retry.

        O consumidor deve reprocessar com sucesso e enviar para fila de validação.

        Args:
            mock_incoming_message: Mensagem RabbitMQ mockada.
            sample_message: Dados da mensagem de exemplo.
        """
        with patch('random.random', return_value=0.5), \
             patch('app.services.status_store.update_status') as mock_update, \
             patch('app.services.rabbitmq.publish_message') as mock_publish:

            await consumer_retry.process_message(mock_incoming_message)

            mock_update.assert_called_once_with(
                "test-trace-123",
                NotificationStatus.REPROCESSING_SUCCESS.value
            )
            mock_publish.assert_called_once_with(
                consumer_retry.VALIDATION_QUEUE,
                sample_message
            )

    @pytest.mark.asyncio
    async def test_final_consumer_success(self, mock_incoming_message: AsyncMock) -> None:
        """
        Testa envio bem-sucedido no consumidor final.

        O consumidor deve enviar com sucesso e marcar como concluído.

        Args:
            mock_incoming_message: Mensagem RabbitMQ mockada.
        """
        with patch('random.random', return_value=0.5), \
             patch('asyncio.sleep'), \
             patch('app.services.status_store.update_status') as mock_update, \
             patch('app.services.rabbitmq.publish_message') as mock_publish:

            await consumer_final.process_message(mock_incoming_message)

            mock_update.assert_called_once_with(
                "test-trace-123",
                NotificationStatus.SENT_SUCCESS.value
            )
            mock_publish.assert_not_called()

    @pytest.mark.asyncio
    async def test_dlq_consumer_logs_message(self, mock_incoming_message: AsyncMock, capsys: Any) -> None:
        """
        Testa que o consumidor DLQ apenas loga mensagens.

        O consumidor DLQ deve apenas logar a mensagem recebida.

        Args:
            mock_incoming_message: Mensagem RabbitMQ mockada.
            capsys: Fixture pytest para capturar saídas do sistema.
        """
        await consumer_dlq.process_message(mock_incoming_message)

        captured = capsys.readouterr()
        assert "[DLQ] Mensagem não processada: test-trace-123" in captured.out
