import pytest
from typing import Dict, Any
from app.services import status_store


class TestStatusStore:

    @pytest.fixture
    def sample_data(self) -> Dict[str, str]:
        """
        Dados de exemplo para testes do status store.

        Returns:
            Dict[str, str]: Dados completos de notificação para testes.
        """
        return {
            "traceId": "test-trace-123",
            "mensagemId": "test-msg-456",
            "conteudoMensagem": "Conteúdo teste",
            "tipoNotificacao": "EMAIL",
            "status": "PENDING"
        }

    def test_save_and_get_status(self, sample_data: Dict[str, str]) -> None:
        """
        Testa salvamento e recuperação de status.

        Deve salvar dados corretamente e recuperá-los integralmente.

        Args:
            sample_data: Dados de exemplo para o teste.
        """
        trace_id = "test-trace-123"

        status_store.save_status(trace_id, sample_data)
        retrieved_data = status_store.get_status(trace_id)

        assert retrieved_data == sample_data
        assert retrieved_data["traceId"] == trace_id

    def test_update_status_existing(self, sample_data: Dict[str, str]) -> None:
        """
        Testa atualização de status de notificação existente.

        Deve atualizar apenas o campo status mantendo outros dados.

        Args:
            sample_data: Dados de exemplo para o teste.
        """
        trace_id = "test-trace-123"

        status_store.save_status(trace_id, sample_data)
        status_store.update_status(trace_id, "SENT_SUCCESS")

        retrieved_data = status_store.get_status(trace_id)
        assert retrieved_data["status"] == "SENT_SUCCESS"
        assert retrieved_data["mensagemId"] == "test-msg-456"

    def test_update_status_non_existent(self) -> None:
        """
        Testa atualização de status para traceId inexistente.

        Deve ignorar silenciosamente tentativas de update em IDs não existentes.
        """
        status_store.update_status("inexistente", "PROCESSING")
        assert status_store.get_status("inexistente") is None

    def test_get_status_not_found(self) -> None:
        """
        Testa recuperação de status não encontrado.

        Deve retornar None para traceId que não existe.
        """
        result = status_store.get_status("inexistente")
        assert result is None

    def test_status_progression_workflow(self) -> None:
        """
        Testa progressão completa de status no workflow.

        Simula uma progressão típica de status durante o pipeline.
        """
        trace_id = "workflow-trace"
        initial_data: Dict[str, str] = {
            "traceId": trace_id,
            "mensagemId": "workflow-msg",
            "conteudoMensagem": "Teste workflow",
            "tipoNotificacao": "EMAIL",
            "status": "PENDING"
        }

        status_store.save_status(trace_id, initial_data)

        statuses = ["PROCESSING", "PROCESSED_INTERMEDIATE", "SENT_SUCCESS"]
        for status in statuses:
            status_store.update_status(trace_id, status)
            data = status_store.get_status(trace_id)
            assert data["status"] == status
