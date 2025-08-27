import pytest
import uuid
from app.utils.helpers import generate_trace_id


class TestHelpers:

    def test_generate_trace_id_returns_valid_uuid(self) -> None:
        """
        Testa se a função retorna UUID válido como string.

        Verifica se o ID gerado é uma string válida e pode ser convertido
        para UUID sem erros.
        """
        trace_id = generate_trace_id()

        assert isinstance(trace_id, str)
        parsed_uuid = uuid.UUID(trace_id)
        assert str(parsed_uuid) == trace_id

    def test_generate_trace_id_uniqueness(self) -> None:
        """
        Testa se a função gera IDs únicos a cada chamada.

        Gera múltiplos IDs e verifica se todos são únicos.
        """
        trace_ids = {generate_trace_id() for _ in range(10)}
        assert len(trace_ids) == 10

    def test_generate_trace_id_format(self) -> None:
        """
        Testa se o UUID retornado está no formato esperado.

        Verifica a estrutura padrão do UUID4 (xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx).
        """
        trace_id = generate_trace_id()

        parts = trace_id.split('-')
        assert len(parts) == 5
        assert len(parts[0]) == 8
        assert len(parts[4]) == 12
