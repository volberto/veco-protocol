# V.eco Protocol v1 — Especificação inicial

**Status:** Draft (proposta para implementação)  
**Versão do protocolo:** `v1`  
**Última revisão:** 2026-12-20

Este documento define o contrato de comunicação entre o V.eco Core e os agentes/dispositivos. É uma especificação inicial: decisões marcadas como **MUST** são requisitos desta versão; itens marcados **SHOULD** são recomendações. Antes de declarar conformidade estável, os schemas e testes de interoperabilidade deverão ser publicados e validados.

## 1. Objetivos e princípios

O protocolo deve:

- funcionar sem Home Assistant; a integração HA é um consumidor/adapter opcional;
- suportar Android, Windows, Linux e dispositivos/serviços integrados;
- identificar cada instalação e cada dispositivo de forma estável;
- anunciar capacidades, em vez de presumir que todos os dispositivos fazem as mesmas coisas;
- separar controle/eventos de transporte de mídia e arquivos;
- ser versionado, extensível, observável e seguro por padrão.

MQTT é o transporte padrão para mensagens de controle, presença, estado, eventos e telemetria. HTTP(S) é usado para APIs, enrollment e transferência/streaming de conteúdo. O protocolo não exige que grandes arquivos trafeguem pelo broker MQTT.

## 2. Terminologia e identificadores

- **Installation:** uma implantação lógica do V.eco Core.
- **Device:** uma instância de agente/dispositivo registrada nessa instalação.
- **Agent:** software que conecta um dispositivo ao Core.
- **Capability:** função anunciada por um dispositivo, por exemplo `media.player`, `camera.stream` ou `system.telemetry`.
- **Command:** solicitação de ação enviada a um dispositivo.
- **Event:** fato ocorrido no dispositivo, sem implicar solicitação.
- **Core:** autoridade de registro, autorização, roteamento e estado.

`installation_id` e `device_id` MUST ser identificadores opacos, únicos e estáveis. Recomenda-se UUID em formato canônico. Não usar endereço IP, hostname, MAC address ou número de telefone como identidade primária. Mudanças de rede ou nome não devem criar uma nova identidade.

Todos os timestamps MUST usar RFC 3339 em UTC, por exemplo `2026-12-20T18:30:00Z`. IDs de mensagem e comando MUST ser únicos dentro da instalação; recomenda-se UUID.

## 3. Estrutura de tópicos MQTT

Todos os tópicos são prefixados por `veco/v1/{installation_id}`.

| Tópico | Direção típica | Retain | Uso |
|---|---|---:|---|
| `devices/{device_id}/availability` | Agent → Core | sim | Presença online/offline |
| `devices/{device_id}/state` | Agent → Core | sim | Estado resumido atual |
| `devices/{device_id}/capabilities` | Agent → Core | sim | Capacidades e versões |
| `devices/{device_id}/telemetry` | Agent → Core | não | Medições periódicas |
| `devices/{device_id}/events` | Agent → Core | não | Eventos |
| `devices/{device_id}/commands` | Core → Agent | não | Comandos |
| `devices/{device_id}/command-results` | Agent → Core | não | Resultado de comandos |

O agente MUST publicar somente nos tópicos autorizados para seu próprio `device_id` e MUST assinar somente os tópicos de comando destinados a ele. O Core MUST aplicar ACLs equivalentes no broker. Clientes não devem receber permissão genérica para publicar ou assinar todos os dispositivos.

### QoS e retenção

- Availability, state e capabilities: QoS 1 e retained.
- Commands e command-results: QoS 1, não retained.
- Events: QoS 1 por padrão, não retained.
- Telemetry: QoS 0 ou 1 conforme criticidade e configuração, não retained.

Mensagens podem ser entregues mais de uma vez. Consumidores MUST tratar comandos e eventos de forma idempotente quando aplicável. Retained messages não são fila de comandos.

## 4. Envelope JSON comum

Mensagens MQTT MUST ser UTF-8 JSON e incluir, quando aplicável:

```json
{
  "protocol": "veco",
  "version": 1,
  "message_id": "019b...",
  "type": "event",
  "installation_id": "installation-uuid",
  "device_id": "device-uuid",
  "timestamp": "2026-12-20T18:30:00Z",
  "payload": {}
}
```

Campos:

- `protocol`: constante `veco`.
- `version`: inteiro da versão principal do protocolo; nesta especificação, `1`.
- `message_id`: identificador único da mensagem.
- `type`: tipo lógico, como `availability`, `state`, `capabilities`, `telemetry`, `event`, `command` ou `command_result`.
- `installation_id`, `device_id`: escopo e origem/destino lógico.
- `timestamp`: instante de criação da mensagem.
- `payload`: objeto específico do tipo.

Implementações MUST ignorar campos opcionais desconhecidos, desde que não alterem a semântica de campos obrigatórios. Campos obrigatórios ausentes, tipos inválidos ou versões principais não suportadas devem ser rejeitados com erro observável, sem executar ações.

## 5. Presença e estado

Availability usa `payload.status` com valores `online` ou `offline`. O agente SHOULD usar MQTT Last Will para publicar `offline` caso a conexão caia inesperadamente. O Core também deve considerar o estado da sessão MQTT e o tempo de expiração/heartbeat; uma retained message antiga não pode, isoladamente, provar que o dispositivo está online.

Exemplo:

```json
{
  "protocol": "veco",
  "version": 1,
  "message_id": "019b...",
  "type": "availability",
  "installation_id": "installation-uuid",
  "device_id": "device-uuid",
  "timestamp": "2026-12-20T18:30:00Z",
  "payload": { "status": "online" }
}
```

State é um resumo de estado atual, não um histórico. O payload pode conter `display_name`, `platform`, `agent_version`, `ip_addresses` (informativas, nunca identidade) e `last_seen`. Dados pessoais ou sensíveis não devem ser publicados sem necessidade.

## 6. Capacidades

O agente MUST anunciar capacidades suportadas e suas versões. Uma capacidade tem nome estável, versão e, opcionalmente, metadados declarativos.

```json
{
  "protocol": "veco",
  "version": 1,
  "message_id": "019b...",
  "type": "capabilities",
  "installation_id": "installation-uuid",
  "device_id": "device-uuid",
  "timestamp": "2026-12-20T18:30:00Z",
  "payload": {
    "capabilities": [
      { "id": "media.player", "version": "1.0" },
      { "id": "system.telemetry", "version": "1.0" }
    ]
  }
}
```

Nomes de capacidade usam namespace em minúsculas, por exemplo `media.player`, `camera.stream`, `voice.satellite`, `remote.session` e `system.telemetry`. A ausência de uma capacidade significa que o Core não pode presumir que a função existe. Parâmetros e comandos válidos de cada capacidade serão definidos em especificações próprias.

## 7. Comandos e resultados

Um comando MUST ter `command_id`, `capability`, `action`, `parameters` e `expires_at`. O Core MUST autorizar a capacidade e a ação antes de publicar. O agente MUST validar novamente a capacidade, os parâmetros, a expiração e as permissões locais antes de executar.

```json
{
  "protocol": "veco",
  "version": 1,
  "message_id": "019b...",
  "type": "command",
  "installation_id": "installation-uuid",
  "device_id": "device-uuid",
  "timestamp": "2026-12-20T18:30:00Z",
  "payload": {
    "command_id": "command-uuid",
    "capability": "media.player",
    "action": "play",
    "parameters": { "media_id": "media-123" },
    "expires_at": "2026-12-20T18:30:30Z"
  }
}
```

O agente MUST publicar exatamente um resultado lógico por comando aceito para processamento. Reentregas com o mesmo `command_id` não podem provocar execução duplicada; o agente deve devolver o resultado armazenado ou indicar que o comando já foi processado.

Resultado:

```json
{
  "protocol": "veco",
  "version": 1,
  "message_id": "019b...",
  "type": "command_result",
  "installation_id": "installation-uuid",
  "device_id": "device-uuid",
  "timestamp": "2026-12-20T18:30:01Z",
  "payload": {
    "command_id": "command-uuid",
    "status": "succeeded",
    "result": {},
    "error": null
  }
}
```

Valores de status: `accepted`, `succeeded`, `failed`, `rejected`, `expired`. Em falhas, `error` SHOULD conter `code` e `message` sem expor segredos ou detalhes internos. Comandos longos podem emitir `accepted` seguido de um resultado terminal; a implementação deve documentar essa semântica para cada capacidade.

## 8. Eventos e telemetria

Eventos descrevem ocorrências discretas, como `media.playback_started`, `media.playback_ended`, `camera.motion_detected` ou `device.permission_changed`. O payload deve incluir um `event_name` e dados específicos.

Telemetria descreve medidas, como bateria, temperatura, uso de CPU ou memória. Cada item deve incluir nome, valor, unidade quando aplicável e timestamp de medição. Telemetria deve ser limitada por frequência e tamanho; dados de alta frequência não devem saturar o broker.

Não enviar áudio, vídeo ou arquivos binários dentro de mensagens MQTT. Publique metadados e referências temporárias autenticadas para transporte HTTP(S)/streaming.

## 9. Enrollment e ciclo de vida

Enrollment é um fluxo HTTPS autenticado e de uso único:

1. O administrador cria um convite no Manager/Core, limitado por validade, número de usos e, quando necessário, tipo de agente/capacidades.
2. O convite pode ser representado por QR Code contendo uma URL HTTPS e um token aleatório de uso único. O QR não deve conter credenciais MQTT permanentes.
3. O agente troca o convite por uma identidade de dispositivo e credenciais próprias através de canal TLS.
4. O Core registra o dispositivo como pendente ou aprovado, conforme política da instalação.
5. Após aprovação, o Core entrega configuração mínima e credenciais individuais, com escopo restrito.
6. O agente conecta ao broker, publica availability e capabilities e passa a operar conforme as ACLs.

Tokens de convite MUST expirar e ser consumidos atomicamente. Credenciais devem ser revogáveis e rotacionáveis. Remover um dispositivo deve revogar suas credenciais, sessões e tokens relacionados.

## 10. Segurança

Implementações conformes MUST:

- usar TLS para MQTT e HTTPS para APIs e transferências;
- emitir credenciais distintas por dispositivo, nunca uma senha compartilhada por toda a frota;
- aplicar ACL por instalação, dispositivo e direção de tópico;
- autorizar comandos por usuário/serviço, dispositivo-alvo e capacidade;
- validar tamanho, schema, expiração e parâmetros de cada comando;
- registrar auditoria de enrollment, revogação, alteração de permissões e comandos sensíveis;
- proteger segredos em armazenamento seguro do sistema operacional;
- não expor broker MQTT, ADB, endpoints de controle ou serviços administrativos diretamente à Internet;
- limitar taxa, tentativas de enrollment e volume de mensagens;
- usar URLs de mídia/arquivo com escopo, expiração e autorização.

A autenticação MQTT não substitui autorização de comandos. Um dispositivo autenticado só pode realizar ações explicitamente autorizadas. Recursos como microfone, câmera, captura de tela e controle remoto exigem consentimento, permissões do sistema operacional e indicadores apropriados.

## 11. Compatibilidade e evolução

A versão principal no tópico e no envelope muda apenas quando houver incompatibilidade. Dentro de v1, novos campos opcionais podem ser adicionados; consumidores devem ignorar campos desconhecidos. Não se deve alterar silenciosamente o significado de campo existente.

Capacidades são versionadas independentemente do envelope. Uma implementação deve anunciar a versão de cada capacidade e negociar/validar compatibilidade antes de enviar comandos específicos.

## 12. Limites e comportamento operacional

- Mensagens MQTT devem ser pequenas; limite recomendado inicial: 256 KiB, preferencialmente muito menores.
- O Core deve aplicar limites configuráveis para payload, frequência e número de conexões.
- Relógios devem ser sincronizados por NTP quando possível.
- A perda de conexão deve resultar em estado de disponibilidade coerente, sem presumir que comandos expirados devam ser executados ao reconectar.
- Logs não devem registrar tokens, senhas, conteúdo privado de mídia ou áudio bruto.
- Ações locais indisponíveis por falta de permissão devem retornar erro explícito, não simular sucesso.

## 13. Conformidade e próximos documentos

Um agente v1 deve, no mínimo, autenticar-se, publicar availability e capabilities, obedecer ACLs, validar comandos e publicar resultados idempotentes. Um Core v1 deve provisionar/revogar dispositivos, validar mensagens, autorizar comandos e manter estado de presença.

Especificações futuras devem detalhar cada capacidade, incluindo schemas e testes:

- `system.telemetry`
- `media.player`
- `camera.stream`
- `voice.satellite`
- `remote.session`
- `homeassistant.discovery`

Este documento é um draft técnico e não declara, por si só, conformidade ou implementação funcional.
