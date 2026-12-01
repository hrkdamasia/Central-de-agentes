# Central de Agentes

Comitê de inteligência e estratégia de investimentos em criptoativos com três agentes de IA que **conversam entre si**, coordenados por um orquestrador:

- **PESKY**: investiga e propõe oportunidades.
- **VALITY**: audita, contesta e emite um veredito independente.
- **TIMENTY**: interroga os dois e formula a estratégia final (ou recomenda aguardar).

Nenhum agente executa operações. O usuário sempre aprova as decisões.

## Status

| Etapa | Situação |
|-------|----------|
| 1. Coleta de dados, indicadores, carteira simulada e monitoramento 3x ao dia (sem IA) | **pronta** |
| 2. Protocolo de mensagens e barramento dos agentes | próxima |
| 3–6. Agentes Pesky, Vality e Timenty | planejadas |

## Etapa 1: o que já funciona

- **Coleta de dados gratuita:** CoinGecko (preços em R$ e US$, ranking), Binance (dados públicos) e Kraken (candles para indicadores e conferência cruzada), além do índice Fear & Greed.
- **Registro de evidências:** cada dado coletado recebe um ID (`EV-000001`) com fonte, horário UTC e hash da resposta original. Os relatórios citam esses IDs.
- **Indicadores técnicos calculados em código:** médias móveis 20/50/200, RSI, MACD, ATR, faixa de 30 dias, volume relativo e tendência.
- **Universo filtrado:** BTC e ETH, mais as 20 maiores moedas com volume mínimo e mais de 1 ano de histórico, excluindo stablecoins e tokens embrulhados.
- **Carteira simulada de R$ 50** que aplica as regras do perfil: perda máxima por operação, máximo de 2 posições, caixa mínimo, freio de perda e desconto de taxas.
- **Checagem com alertas:** stop ou alvo atingido ou próximo, movimento forte, cruzamento da média de 200 dias, sentimento extremo, divergência entre fontes e falha de coleta. Quando uma fonte falha, nada é estimado no lugar.
- **Execução automática 3x ao dia** (08:30, 15:30 e 21:30, horário de Brasília) via GitHub Actions, com aviso pelo Telegram.

## Como usar

Requer Python 3.11 ou mais recente. Não há dependências para rodar; os testes usam `pytest`.

Checagem completa, mostrando o resultado na tela:

```bash
python -m comite checar --sem-envio
```

Ver a carteira simulada:

```bash
python -m comite carteira mostrar
```

Registrar uma compra simulada (valores em R$; o preço atual é buscado automaticamente):

```bash
python -m comite carteira comprar BTC --valor 15 --stop 315000 --alvo 360000 --alvo 380000
```

Registrar uma venda simulada (total ou parcial):

```bash
python -m comite carteira vender <id-da-posicao> --fracao 0.5 --motivo "alvo 1"
```

Rodar os testes:

```bash
python -m pytest -q
```

O relatório completo de cada checagem fica em `relatorios/`, e as evidências em `dados/evidencias/`.

## Configurar o aviso no Telegram (gratuito)

1. No Telegram, abra uma conversa com **@BotFather**, envie `/newbot` e siga as instruções. Ele devolve um **token**.
2. Abra a conversa com o seu bot novo e envie qualquer mensagem.
3. Acesse `https://api.telegram.org/bot<SEU_TOKEN>/getUpdates` no navegador e copie o número em `"chat":{"id": ...}`. Esse é o **chat id**.
4. No GitHub, vá em **Settings → Secrets and variables → Actions** do repositório e crie dois segredos: `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID`.

Sem esses segredos, a checagem roda normalmente e o resumo aparece apenas no log do GitHub Actions.

## Documentação

- [Arquitetura](docs/ARQUITETURA.md)
- [Decisões de configuração](docs/DECISOES.md)
- [Protocolo de comunicação](docs/PROTOCOLO.md)
- [Esquema da estratégia final](docs/schemas/estrategia.md)
- Agentes: [Pesky](docs/agentes/PESKY.md) · [Vality](docs/agentes/VALITY.md) · [Timenty](docs/agentes/TIMENTY.md)

> Análise informativa, sem garantia de retorno. O sistema não executa operações.
