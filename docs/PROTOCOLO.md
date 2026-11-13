# Protocolo de Comunicação entre Agentes

Define o formato das mensagens trocadas no barramento. Todas as mensagens são JSON validado por esquema (pydantic) antes de serem entregues.

## 1. Envelope de mensagem

```json
{
  "id": "MSG-0017",
  "sessao_id": "SES-2026-11-13-001",
  "fase": "AUDITORIA",
  "rodada": 2,
  "de": "VALITY",
  "para": ["PESKY"],
  "tipo": "CHALLENGE",
  "em_resposta_a": "MSG-0012",
  "questao_id": "Q-0005",
  "bloqueante": true,
  "assunto": "Volume de 24h do ativo X diverge entre fontes",
  "corpo": "Texto explicativo do agente.",
  "referencias": {
    "artefatos": ["ART-PESQ-v2#oportunidade-1"],
    "afirmacoes": ["AF-0031"],
    "evidencias": ["EV-0042", "EV-0057"]
  },
  "criado_em": "2026-11-13T14:32:10Z"
}
```

| Campo | Regra |
|-------|-------|
| `de` / `para` | `PESKY`, `VALITY`, `TIMENTY`, `COORDENADOR` |
| `tipo` | `TASK`, `REPORT`, `CHALLENGE`, `REQUEST`, `RESPONSE`, `VERDICT`, `STRATEGY`, `ESCALATION` |
| `em_resposta_a` | obrigatório em `RESPONSE` |
| `questao_id` | obrigatório em `CHALLENGE`, `REQUEST` e `RESPONSE`; o orquestrador cria a questão ao receber o primeiro |
| `bloqueante` | só em `CHALLENGE`/`REQUEST`; bloqueante impede avançar de fase enquanto aberta |
| `referencias.evidencias` | IDs que existem no registro de evidências da sessão |

## 2. Afirmação (unidade de verificação)

Relatórios são compostos de **afirmações** individuais, para que o Vality possa confirmar ou rejeitar item a item.

```json
{
  "id": "AF-0031",
  "texto": "O volume negociado em 24h do ativo X subiu 85% em relação à média de 30 dias.",
  "tipo": "DADO",
  "status": "CONFIRMADO",
  "evidencias": ["EV-0042"],
  "autor": "PESKY",
  "verificado_por": "VALITY"
}
```

- `tipo`: `DADO` (fato medido), `INTERPRETACAO` (leitura de dados), `HIPOTESE` (expectativa futura).
- `status`: `NAO_VERIFICADO` → `CONFIRMADO` | `REJEITADO` | `INCERTO`.
- `DADO` sem evidência é inválido. `HIPOTESE` nunca pode ter status `CONFIRMADO`.

## 3. Evidência (registrada automaticamente pela ferramenta)

```json
{
  "id": "EV-0042",
  "ferramenta": "mercado.volume_24h",
  "fonte": "CoinGecko",
  "endpoint": "https://api.coingecko.com/api/v3/...",
  "parametros": {"ativo": "x", "moeda": "usd"},
  "valor": {"volume_24h_usd": 123456789.0},
  "coletado_em": "2026-11-13T14:05:02Z",
  "hash_resposta": "sha256:…",
  "solicitado_por": "PESKY"
}
```

Os agentes **não escrevem** evidências; elas são criadas pelo wrapper de proveniência quando uma ferramenta é chamada. O agente só cita o ID.

## 4. Questão (thread de contestação)

```json
{
  "id": "Q-0005",
  "aberta_por": "VALITY",
  "dirigida_a": "PESKY",
  "tipo": "CHALLENGE",
  "bloqueante": true,
  "estado": "RESPONDIDA",
  "mensagens": ["MSG-0017", "MSG-0021"],
  "resolucao": null
}
```

Ciclo de vida: `ABERTA` → `RESPONDIDA` → (`ACEITA` | `REJEITADA` | volta para `ABERTA` com nova contestação) → `IMPASSE` se atingir o limite de rodadas.

Somente quem abriu a questão pode marcá-la `ACEITA` ou `REJEITADA`.

## 5. Resultado de turno (o que cada agente devolve ao orquestrador)

```json
{
  "agente": "VALITY",
  "mensagens": [ { "...envelope sem id/criado_em..." } ],
  "artefatos": [ { "tipo": "VERDICT", "conteudo": { } } ],
  "atualizacoes_questoes": [ {"questao_id": "Q-0003", "novo_estado": "ACEITA", "motivo": "…"} ],
  "pronto_para_avancar": false,
  "notas_internas": "opcional; não é entregue a outros agentes"
}
```

O orquestrador preenche `id`, `criado_em`, `sessao_id`, `fase` e `rodada`.

## 6. Exemplo de troca real

```
MSG-0010 COORDENADOR → PESKY      TASK      "Iniciar pesquisa. Perfil: moderado, 10.000 USD, 1–3 meses."
MSG-0011 PESKY → VALITY           REPORT    ART-PESQ-v1 (3 oportunidades, 24 afirmações, 31 evidências)
MSG-0012 VALITY → PESKY           CHALLENGE Q-0001 bloqueante: AF-0007 cita RSI 28, recálculo deu 41 (EV-0040)
MSG-0013 VALITY → PESKY           REQUEST   Q-0002 não bloqueante: falta desbloqueio de tokens previsto do ativo B
MSG-0014 PESKY → VALITY           RESPONSE  Q-0001: usou timeframe 4h, não diário; corrige AF-0007 (EV-0045)
MSG-0015 PESKY → VALITY           RESPONSE  Q-0002: desbloqueio de 4% do supply em 12 dias (EV-0046)
MSG-0016 PESKY → VALITY           REPORT    ART-PESQ-v2
MSG-0017 VALITY → todos           VERDICT   ART-VER-v1: 19 confirmadas, 2 rejeitadas, 3 incertas
MSG-0018 TIMENTY → VALITY         REQUEST   "As 3 incertas afetam a tese do ativo A?"
MSG-0019 TIMENTY → PESKY          REQUEST   "Qual liquidez no book a ±2% para o ativo A?"
MSG-0020 VALITY → TIMENTY         RESPONSE  ...
MSG-0021 PESKY → TIMENTY          RESPONSE  ... (EV-0052)
MSG-0022 TIMENTY → VALITY         STRATEGY  ART-EST-v1
MSG-0023 VALITY → TIMENTY         CHALLENGE "Stop em 0,92 está acima da mínima de 7 dias (EV-0049); invalidação mal posicionada"
MSG-0024 TIMENTY → VALITY         STRATEGY  ART-EST-v2
MSG-0025 VALITY → COORDENADOR     RESPONSE  "Estratégia coerente com o veredito"
MSG-0026 COORDENADOR → USUÁRIO    relatório final + anexo do debate
```
