import pytest
import json
from typing import Dict
from unittest.mock import AsyncMock, patch
from app.services import rabbitmq


class TestRabbitMQService:

    @pytest.fixture
    def notification_message(self) -> Dict[str, str]:
        """
        Mensagem de notificação para testes do RabbitMQ.

        Returns:
            Dict[str, str]: Dados de mensagem completos para testes de publicação.
        """
        return {
            "traceId": "test-trace-123",
            "mensagemId": "test-msg-456",
            "conteudoMensagem": "Conteúdo de teste",
            "tipoNotificacao": "EMAIL"
        }

    def test_get_rabbit_url_success(self) -> None:
        """
        Testa obtenção bem-sucedida da URL do RabbitMQ.

        Deve retornar a URL quando a variável de ambiente existe.
        """
        with patch.dict('os.environ', {'RABBIT_URL': 'amqp://test-url'}):
            assert rabbitmq.get_rabbit_url() == 'amqp://test-url'

    def test_get_rabbit_url_missing_raises_error(self) -> None:
        """
        Testa erro quando URL do RabbitMQ não está definida.

        Deve lançar ValueError quando RABBIT_URL não está configurada.
        """
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(ValueError, match="RABBIT_URL deve ser definida"):
                rabbitmq.get_rabbit_url()

    @pytest.mark.asyncio
    async def test_publish_message_success(self, notification_message: Dict[str, str]) -> None:
        """
        TESTE PRINCIPAL DO DESAFIO: Verificar publicação de mensagem no RabbitMQ.

        Este é o teste unitário específico solicitado no desafio para testar
        a função de publicação de mensagem usando mocks sem conexão real.

        Args:
            notification_message: Dados da mensagem para teste de publicação.
        """
        queue_name = "fila.notificacao.entrada.gabriel"

        mock_channel = AsyncMock()
        mock_queue = AsyncMock()
        mock_channel.declare_queue.return_value = mock_queue

        with patch('app.services.rabbitmq.get_channel', return_value=mock_channel):
            await rabbitmq.publish_message(queue_name, notification_message)

            mock_channel.declare_queue.assert_called_once_with(queue_name, durable=True)
            mock_channel.default_exchange.publish.assert_called_once()

            call_args = mock_channel.default_exchange.publish.call_args
            published_message = call_args[0][0]
            routing_key = call_args[1]['routing_key']

            assert routing_key == queue_name
            expected_json = json.dumps(notification_message)
            assert published_message.body == expected_json.encode()

    @pytest.mark.asyncio
    async def test_publish_message_handles_connection_error(self, notification_message: Dict[str, str]) -> None:
        """
        Testa tratamento de erro de conexão na publicação.

        Deve propagar erro de conexão quando a conexão falha.

        Args:
            notification_message: Dados da mensagem para teste de erro.
        """
        with patch('app.services.rabbitmq.get_channel', side_effect=ConnectionError("Falha conexão")):
            with pytest.raises(ConnectionError):
                await rabbitmq.publish_message("test.queue", notification_message)
