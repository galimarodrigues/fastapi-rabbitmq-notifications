from typing import Dict, Optional, Any

_status_store: Dict[str, Dict[str, Any]] = {}

def save_status(trace_id: str, data: Dict[str, Any]) -> None:
    """
    Salva o status completo de uma notificação.

    Args:
        trace_id (str): Identificador único da notificação.
        data (Dict[str, Any]): Dados completos da notificação incluindo status.
    """
    _status_store[trace_id] = data

def update_status(trace_id: str, status: str) -> None:
    """
    Atualiza apenas o status de uma notificação existente.

    Args:
        trace_id (str): Identificador único da notificação.
        status (str): Novo status da notificação.
    """
    if trace_id in _status_store:
        _status_store[trace_id]["status"] = status

def get_status(trace_id: str) -> Optional[Dict[str, Any]]:
    """
    Recupera os dados completos de uma notificação.

    Args:
        trace_id (str): Identificador único da notificação.

    Returns:
        Optional[Dict[str, Any]]: Dados da notificação ou None se não encontrada.
    """
    return _status_store.get(trace_id)
