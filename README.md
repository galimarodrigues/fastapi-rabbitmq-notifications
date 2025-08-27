# Sistema de Notificações FastAPI com RabbitMQ

## Visão Geral

Um sistema robusto de notificações assíncronas construído com FastAPI e RabbitMQ que processa notificações através de um pipeline multi-etapas com mecanismos automáticos de retry e tratamento de falhas. O sistema recebe requisições HTTP, as publica em filas RabbitMQ e as processa através de diferentes estágios mantendo rastreamento detalhado do status.

## Principais Funcionalidades

- **Processamento Assíncrono**: Implementação completa com async/await para alta performance
- **Pipeline Multi-Etapas**: Entrada → Retry → Validação/Final → Dead Letter Queue
- **Tolerância a Falhas**: Mecanismos automáticos de retry com taxas de falha configuráveis
- **Rastreamento de Status**: Rastreamento completo do ciclo de vida das notificações com IDs únicos
- **API RESTful**: Endpoints HTTP limpos para envio de notificações e consulta de status
- **Armazenamento em Memória**: Persistência de status em memória para desenvolvimento e testes
- **Testes Abrangentes**: Suíte completa de testes com mocking e fixtures

## Arquitetura

O sistema implementa um pipeline sofisticado de processamento de mensagens:

1. **Camada de API HTTP**: Recebe requisições de notificação e fornece consultas de status
2. **Publicador de Mensagens**: Envia mensagens para filas RabbitMQ com serialização adequada
3. **Pipeline de Consumidores**:
   - **Consumidor de Entrada**: Processamento inicial com taxa de falha simulada de 10-15%
   - **Consumidor de Retry**: Reprocessa mensagens falhadas com taxa de falha de 20%
   - **Consumidor Final**: Lida com validação/envio com taxa de falha de 5%
   - **Consumidor DLQ**: Registra mensagens que falharam em todas as tentativas de retry

## Estrutura do Projeto

```
fastapi-rabbitmq-notifications/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Ponto de entrada da aplicação FastAPI
│   ├── api/
│   │   └── routes.py           # Definição dos endpoints HTTP
│   ├── models/
│   │   └── schemas.py          # Modelos Pydantic e enums
│   ├── services/
│   │   ├── rabbitmq.py         # Conexão RabbitMQ e publicação
│   │   └── status_store.py     # Gerenciamento de status em memória
│   ├── utils/
│   │   └── helpers.py          # Funções utilitárias (geração UUID)
│   └── workers/
│       ├── consumer_entry.py   # Consumidor de ponto de entrada
│       ├── consumer_retry.py   # Consumidor de mecanismo de retry
│       ├── consumer_final.py   # Consumidor de validação final
│       └── consumer_dlq.py     # Consumidor da dead letter queue
├── tests/
│   ├── conftest.py            # Configuração de testes e fixtures
│   ├── test_api_routes.py     # Testes dos endpoints da API
│   ├── test_consumers.py      # Testes dos consumidores de mensagem
│   ├── test_helpers.py        # Testes das funções utilitárias
│   ├── test_rabbitmq.py       # Testes do serviço RabbitMQ
│   └── test_status_store.py   # Testes do gerenciamento de status
├── .env                       # Variáveis de ambiente (não no repo)
├── .env.example              # Template de ambiente
├── requirements.txt          # Dependências Python
└── pytest.ini              # Configuração de testes
```

## Pré-requisitos

- Python 3.11 ou superior
- Servidor RabbitMQ
- Gerenciador de pacotes pip

## Instalação

1. **Clone o repositório** (se aplicável):
   ```bash
   git clone git@github.com:galimarodrigues/fastapi-rabbitmq-notifications.git
   cd fastapi-rabbitmq-notifications
   ```

2. **Crie um ambiente virtual**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # No Windows: venv\Scripts\activate
   ```

3. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente**:
   ```bash
   cp .env.example .env
   ```
   
   Edite o arquivo `.env` com sua string de conexão RabbitMQ:
   ```
   RABBIT_URL=amqps://usuario:senha@host/vhost
   ```

## Executando a Aplicação

### 1. Inicie o Servidor FastAPI

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Inicie os Consumidores de Mensagem

Cada consumidor deve executar em um terminal/processo separado:

```bash
# Terminal 1 - Consumidor de Entrada
python -m app.workers.consumer_entry

# Terminal 2 - Consumidor de Retry
python -m app.workers.consumer_retry

# Terminal 3 - Consumidor Final
python -m app.workers.consumer_final

# Terminal 4 - Consumidor da Dead Letter Queue
python -m app.workers.consumer_dlq
```

## Endpoints da API

### Enviar Notificação
**POST** `/api/notificar`

**Corpo da Requisição**:
```json
{
  "mensagemId": "uuid-opcional-aqui",
  "conteudoMensagem": "Conteúdo da sua mensagem de notificação",
  "tipoNotificacao": "EMAIL"
}
```

**Resposta** (HTTP 202):
```json
{
  "traceId": "uuid-trace-gerado",
  "mensagemId": "uuid-mensagem",
  "message": "Notificação recebida e enfileirada para processamento"
}
```

**Tipos de Notificação**: `EMAIL`, `SMS`, `PUSH`

### Verificar Status
**GET** `/api/notificacao/status/{traceId}`

**Resposta** (HTTP 200):
```json
{
  "traceId": "uuid-trace",
  "mensagemId": "uuid-mensagem",
  "conteudoMensagem": "Conteúdo da sua mensagem",
  "tipoNotificacao": "EMAIL",
  "status": "SENT_SUCCESS"
}
```

**Possíveis Valores de Status**:
- `RECEIVED` - Recepção inicial
- `INITIAL_PROCESSING_FAILED` - Falhou no consumidor de entrada
- `PROCESSED_INTERMEDIATE` - Processado com sucesso na entrada
- `FINAL_REPROCESSING_FAILED` - Falhou no consumidor de retry
- `REPROCESSING_SUCCESS` - Reprocessado com sucesso
- `FINAL_SEND_FAILED` - Falhou no consumidor final
- `SENT_SUCCESS` - Enviado com sucesso

## Testes

O projeto inclui uma suíte abrangente de testes usando pytest com suporte async e mocking.

### Executar Todos os Testes
```bash
pytest
```

### Executar Testes com Cobertura
```bash
pytest --cov=app --cov-report=html
```

### Executar Categorias Específicas de Testes
```bash
# Apenas testes da API
pytest tests/test_api_routes.py

# Apenas testes de consumidores
pytest tests/test_consumers.py

# Apenas testes de serviços
pytest tests/test_rabbitmq.py tests/test_status_store.py

# Saída verbosa
pytest -v

# Parar na primeira falha
pytest -x
```

### Estrutura dos Testes

- **`conftest.py`**: Fixtures compartilhadas e configuração de testes
- **`test_api_routes.py`**: Funcionalidade dos endpoints HTTP
- **`test_consumers.py`**: Lógica de processamento de mensagens
- **`test_rabbitmq.py`**: Integração do serviço RabbitMQ
- **`test_status_store.py`**: Funcionalidade de gerenciamento de status
- **`test_helpers.py`**: Validação das funções utilitárias

Os testes usam mocking para simular interações RabbitMQ sem exigir uma conexão ativa, garantindo execução rápida e confiável dos testes.

## Fluxo de Processamento de Mensagens

1. **Requisição HTTP** → API valida e gera `traceId`
2. **Fila de Entrada** → Processa com simulação de falha de 10-15%
3. **Caminho de Sucesso** → Move para Fila de Validação
4. **Caminho de Falha** → Move para Fila de Retry
5. **Fila de Retry** → Reprocessa com taxa de falha de 20%
6. **Fila Final** → Valida/envia com taxa de falha de 5%
7. **Sucesso** → Status marcado como `SENT_SUCCESS`
8. **Falha Final** → Mensagem enviada para Dead Letter Queue

## Configuração

### Variáveis de Ambiente
- `RABBIT_URL`: String completa de conexão AMQP incluindo credenciais

### Nomes das Filas
Todas as filas seguem o padrão: `fila.notificacao.[etapa].[identificador]`
- Entrada: `fila.notificacao.entrada.gabriel`
- Retry: `fila.notificacao.retry.gabriel`
- Validação: `fila.notificacao.validacao.gabriel`
- DLQ: `fila.notificacao.dlq.gabriel`