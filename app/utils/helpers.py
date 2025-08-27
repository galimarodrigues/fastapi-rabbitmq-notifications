import uuid


def generate_trace_id() -> str:
    """
    Gera um identificador único (UUID4) para rastreamento de notificações.

    Returns:
        str: UUID4 como string para uso como traceId ou mensagemId.
    """
    return str(uuid.uuid4())