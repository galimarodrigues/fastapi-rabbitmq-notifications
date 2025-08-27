from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class NotificationType(str, Enum):
    """
    Enum para tipos de notificação suportados pelo sistema.

    Attributes:
        EMAIL: Notificação por email
        SMS: Notificação por SMS
        PUSH: Notificação push
    """
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"

class NotificationStatus(str, Enum):
    """
    Enum para status possíveis de uma notificação no pipeline.

    Attributes:
        RECEIVED: Recebido (status inicial)
        INITIAL_PROCESSING_FAILED: Falha no processamento inicial
        PROCESSED_INTERMEDIATE: Processado intermediário
        FINAL_REPROCESSING_FAILED: Falha final no reprocessamento
        REPROCESSING_SUCCESS: Reprocessado com sucesso
        FINAL_SEND_FAILED: Falha no envio final
        SENT_SUCCESS: Enviado com sucesso
    """
    RECEIVED = "RECEBIDO"
    INITIAL_PROCESSING_FAILED = "FALHA_PROCESSAMENTO_INICIAL"
    PROCESSED_INTERMEDIATE = "PROCESSADO_INTERMEDIARIO"
    FINAL_REPROCESSING_FAILED = "FALHA_FINAL_REPROCESSAMENTO"
    REPROCESSING_SUCCESS = "REPROCESSADO_COM_SUCESSO"
    FINAL_SEND_FAILED = "FALHA_ENVIO_FINAL"
    SENT_SUCCESS = "ENVIADO_SUCESSO"

class NotificationRequest(BaseModel):
    """
    Modelo para requisição de envio de notificação.

    Attributes:
        mensagemId: UUID opcional da mensagem (gerado automaticamente se não fornecido)
        conteudoMensagem: Conteúdo textual da notificação
        tipoNotificacao: Tipo da notificação (EMAIL, SMS ou PUSH)
    """
    mensagemId: Optional[str] = Field(None, description="UUID da mensagem")
    conteudoMensagem: str = Field(..., description="Conteúdo da notificação", min_length=1)
    tipoNotificacao: NotificationType = Field(..., description="Tipo da notificação")

class NotificationStatusResponse(BaseModel):
    """
    Modelo para resposta de consulta de status de notificação.

    Attributes:
        traceId: Identificador único da notificação
        mensagemId: UUID da mensagem
        conteudoMensagem: Conteúdo da notificação
        tipoNotificacao: Tipo da notificação
        status: Status atual da notificação
    """
    traceId: str = Field(..., description="Identificador único da notificação")
    mensagemId: str = Field(..., description="UUID da mensagem")
    conteudoMensagem: str = Field(..., description="Conteúdo da notificação")
    tipoNotificacao: NotificationType = Field(..., description="Tipo da notificação")
    status: NotificationStatus = Field(..., description="Status atual da notificação")
