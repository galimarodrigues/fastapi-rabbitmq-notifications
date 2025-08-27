import pytest
from typing import Dict, Any, List
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


class TestAPIRoutes:

    @pytest.fixture
    def client(self) -> TestClient:
        """
        Cliente de teste FastAPI.

        Returns:
            TestClient: Cliente configurado para testes da API.
        """
        return TestClient(app)

    @pytest.fixture
    def valid_payload(self) -> Dict[str, str]:
        """
        Payload válido para notificação.

        Returns:
            Dict[str, str]: Dados válidos para teste de envio de notificação.
        """
        return {
            "conteudoMensagem": "Mensagem de teste",
            "tipoNotificacao": "EMAIL"
        }

    def test_notificar_endpoint_success(self, client: TestClient, valid_payload: Dict[str, str]) -> None:
        """
        Testa o endpoint de envio de notificação com payload válido.

        Deve aceitar notificação válida e retornar HTTP 202 com traceId e mensagemId.

        Args:
            client: Cliente de teste FastAPI.
            valid_payload: Payload válido para o teste.
        """
        with patch('app.api.routes.rabbitmq.publish_message') as mock_publish, \
             patch('app.api.routes.status_store.save_status') as mock_save, \
             patch('app.api.routes.generate_trace_id', side_effect=['trace-123', 'msg-456']):

            response = client.post("/api/notificar", json=valid_payload)

            assert response.status_code == 202
            data = response.json()
            assert data["traceId"] == "trace-123"
            assert data["mensagemId"] == "msg-456"

            mock_save.assert_called_once()
            mock_publish.assert_called_once()

    def test_notificar_endpoint_invalid_payload(self, client: TestClient) -> None:
        """
        Testa o endpoint de envio com payloads inválidos.

        Deve rejeitar payload inválido com HTTP 422.

        Args:
            client: Cliente de teste FastAPI.
        """
        invalid_payloads: List[Dict[str, Any]] = [
            {},
            {"conteudoMensagem": "teste"},
            {"tipoNotificacao": "EMAIL"},
        ]

        for payload in invalid_payloads:
            response = client.post("/api/notificar", json=payload)
            assert response.status_code == 422

    def test_get_status_endpoint_success(self, client: TestClient) -> None:
        """
        Testa consulta de status de notificação existente.

        Deve retornar HTTP 200 com dados completos da notificação.

        Args:
            client: Cliente de teste FastAPI.
        """
        mock_status: Dict[str, str] = {
            "traceId": "trace-123",
            "mensagemId": "msg-456",
            "conteudoMensagem": "Teste",
            "tipoNotificacao": "EMAIL",
            "status": "ENVIADO_SUCESSO"
        }

        with patch('app.api.routes.status_store.get_status', return_value=mock_status):
            response = client.get("/api/notificacao/status/trace-123")

            assert response.status_code == 200
            data = response.json()
            assert data["traceId"] == "trace-123"
            assert data["status"] == "ENVIADO_SUCESSO"

    def test_get_status_endpoint_not_found(self, client: TestClient) -> None:
        """
        Testa consulta de status para traceId inexistente.

        Deve retornar HTTP 404 com mensagem de erro apropriada.

        Args:
            client: Cliente de teste FastAPI.
        """
        with patch('app.api.routes.status_store.get_status', return_value=None):
            response = client.get("/api/notificacao/status/inexistente")

            assert response.status_code == 404
            assert "TraceId não encontrado" in response.json()["detail"]
