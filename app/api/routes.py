from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from app.models.schemas import NotificationRequest, NotificationStatusResponse, NotificationStatus, NotificationType
from app.services import status_store, rabbitmq
from app.utils.helpers import generate_trace_id

router: APIRouter = APIRouter()

@router.post("/notificar", status_code=202)
async def notificar(payload: NotificationRequest) -> Dict[str, str]:
    """
    Endpoint para envio de notificação.

    Recebe uma notificação, gera traceId único, persiste o status inicial
    em memória e publica a mensagem na fila RabbitMQ para processamento assíncrono.

    Args:
        payload (NotificationRequest): Dados da notificação contendo mensagemId (opcional),
                                     conteudoMensagem e tipoNotificacao.

    Returns:
        Dict[str, str]: Dicionário contendo traceId e mensagemId para rastreamento.

    Raises:
        HTTPException: Erro 500 em caso de falha interna no servidor.
    """
    try:
        trace_id: str = generate_trace_id()
        mensagem_id: str = payload.mensagemId or generate_trace_id()

        status_store.save_status(
            trace_id,
            {
                "traceId": trace_id,
                "mensagemId": mensagem_id,
                "conteudoMensagem": payload.conteudoMensagem,
                "tipoNotificacao": payload.tipoNotificacao.value,
                "status": NotificationStatus.RECEIVED.value,
            }
        )

        await rabbitmq.publish_message(
            queue_name="fila.notificacao.entrada.gabriel",
            message={
                "traceId": trace_id,
                "mensagemId": mensagem_id,
                "conteudoMensagem": payload.conteudoMensagem,
                "tipoNotificacao": payload.tipoNotificacao.value,
            }
        )

        return {
            "traceId": trace_id,
            "mensagemId": mensagem_id,
            "message": "Notificação recebida e enfileirada para processamento"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/notificacao/status/{trace_id}", response_model=NotificationStatusResponse)
async def get_status(trace_id: str) -> NotificationStatusResponse:
    """
    Endpoint para consulta de status de notificação.

    Permite consultar o histórico de status de uma notificação específica
    através do traceId fornecido.

    Args:
        trace_id (str): Identificador único da notificação (traceId).

    Returns:
        NotificationStatusResponse: Dados completos da notificação incluindo
                                  traceId, mensagemId, conteúdo, tipo e status atual.

    Raises:
        HTTPException: Erro 404 se o traceId não for encontrado.
    """
    status: Dict[str, Any] | None = status_store.get_status(trace_id)
    if not status:
        raise HTTPException(status_code=404, detail="TraceId não encontrado")

    return NotificationStatusResponse(
        traceId=status["traceId"],
        mensagemId=status["mensagemId"],
        conteudoMensagem=status["conteudoMensagem"],
        tipoNotificacao=NotificationType(status["tipoNotificacao"]),
        status=NotificationStatus(status["status"])
    )
