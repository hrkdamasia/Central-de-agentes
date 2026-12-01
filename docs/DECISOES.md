# Decisões de configuração (versão 2)

Registro das escolhas feitas com o usuário. v1 em 2026-12-01; v2 em 2026-12-01 após definição de capital (R$ 50) e orçamento baixo.

## 0. Princípio de custo

Com capital inicial de R$ 50, **o custo de rodar o sistema precisa ser muito menor que o lucro possível**. Por isso:

- tudo o que pode ser feito por código comum (buscar preços, calcular indicadores, checar stop/alvo, enviar alertas) **não usa IA** e custa zero;
- a IA (o comitê Pesky/Vality/Timenty) só é chamada para **decidir**: uma vez por semana ou quando um alerta exigir;
- teto de gasto mensal com IA configurado no código; ao atingir, o sistema só monitora e avisa.

## 1. Fontes de dados (todas gratuitas)

| Fonte | O que fornece | Usado por |
|-------|---------------|-----------|
| CoinGecko | preço, volume, capitalização, ranking, histórico | código de coleta e Pesky |
| API pública de mercado da corretora escolhida (+ uma segunda para conferência) | preço em reais, candles, book, funding | código de coleta, Pesky e Vality |
| DefiLlama | TVL, receitas, stablecoins, desbloqueios de tokens | Pesky e Vality |
| Fear & Greed Index | sentimento | código de coleta |
| FRED | juros dos EUA, inflação, dólar | código de coleta |
| Busca web | notícias e eventos | Pesky e Vality (uso limitado por custo) |

## 2. Fases do usuário

| Fase | Capital | Objetivo |
|------|---------|----------|
| **A. Simulação** (enquanto o sistema é construído e por ~4 semanas depois) | R$ 50 fictícios | validar se as recomendações do comitê funcionam, sem risco |
| **B. Aprendizado com dinheiro real** | R$ 50 | aprender a operar com perdas mínimas; foco em processo, não em lucro |
| **C. Crescimento** | capital + lucros realizados + aportes que o usuário decidir | aumentar posições conforme o capital cresce |

## 3. Perfil de risco: "Iniciante — capital pequeno, crescimento gradual"

| Parâmetro | Valor (com R$ 50) |
|-----------|-------------------|
| Risco máximo por operação | 2–3% do capital → **R$ 1,00 a 1,50** de perda se o stop for atingido |
| Posições abertas ao mesmo tempo | **no máximo 2** (com R$ 50, dividir em mais vira só taxa) |
| Tamanho de posição | respeita o mínimo de compra da corretora; R$ 15–25 por posição |
| Camadas permitidas | Núcleo (BTC/ETH) e Grandes (top 20). Médias liberadas só quando o capital passar de R$ 500 |
| Caixa mínimo | 20% |
| Freio de perda | queda de 10% do pico → só AGUARDAR até revisão com o usuário |
| Taxas | o Timenty desconta taxa de compra + venda + spread de cada projeção; operação cujo alvo não cobre as taxas com folga é descartada |
| Alavancagem, futuros, empréstimos | **proibidos** |
| Crescimento | lucros realizados voltam ao capital; limites de posição e camadas sobem por faixa de capital (R$ 500, R$ 2.000, R$ 10.000) |

## 4. Universo de ativos: aberto, com filtros

Camadas: **Núcleo** (BTC, ETH) · **Grandes** (top 20, sem stablecoins/tokens embrulhados) · **Médias** (21–100, bloqueadas até R$ 500) · **Especulativas** (fora).

Filtros eliminatórios: disponível na corretora do usuário; volume diário ≥ US$ 200 milhões; > 12 meses de histórico; sem desbloqueio > 2% da oferta circulante em 30 dias; sem incidente grave não resolvido.

## 5. Variáveis analisadas

| Grupo | Variáveis | Calculado por |
|-------|-----------|---------------|
| Macro | juros dos EUA, DXY, fluxos de ETFs, calendário econômico | código + Pesky |
| Estrutura do mercado | dominância do BTC, capitalização total, stablecoins, Fear & Greed | código |
| Tendência | médias móveis 20/50/200, suportes e resistências | código |
| Momento | RSI, MACD, força relativa contra o BTC | código |
| Volatilidade | ATR (base do stop) | código |
| Volume e liquidez | volume vs. média de 30 dias, profundidade do book | código |
| Derivativos | funding, open interest | código |
| Fundamentos e tokenomics | TVL, receita, FDV/capitalização, desbloqueios | código + Pesky |
| Eventos | atualizações, regulação, notícias | Pesky (busca web) |

## 6. Prazo e acompanhamento

- Swing trade de **2 a 8 semanas**, gráfico diário com refinamento em 4h; teto de 3 meses.
- **Monitoramento 3x ao dia, sem IA (custo zero):** 08:30, 15:30, 21:30 (Brasília). Mensagem curta: preço das posições, distância até stop/alvo, Fear & Greed, alerta se algo mudou.
- **Comitê de IA:** 1x por semana (sugestão: domingo à noite) + no máximo 2 análises extras por mês disparadas por alerta.
- Execução: agendador gratuito (GitHub Actions) — sem servidor pago.
- Notificações: bot do Telegram (gratuito) ou e-mail.

## 7. Orçamento de IA

| Item | Configuração | Estimativa |
|------|--------------|------------|
| Monitoramento 3x/dia | sem IA | **R$ 0** |
| Análise semanal do comitê | Claude Haiku 5.5 nos três agentes; busca web limitada a ~5 consultas | US$ 0,05–0,15 por análise |
| Mês típico (4 semanais + até 2 extras) | | **≈ US$ 0,30–1,00 (≈ R$ 2–6)** |
| Teto rígido mensal | configurável | padrão US$ 2 (≈ R$ 11) |
| Modo "qualidade" opcional | Claude Sonnet 5.5 só no Timenty | +US$ 0,20–0,50 por análise |

Estimativas a medir nas primeiras execuções. A API da Anthropic é paga à parte da assinatura do app, com créditos pré-pagos.

## 8. Corretora

Usuário ainda não tem conta. Critérios: depósito por PIX, compra mínima baixa, taxa baixa, oferta de BTC/ETH e top 20, autenticação em dois fatores, API pública de preços. Escolha pendente com o usuário. O sistema **nunca** recebe chave com permissão de negociar ou sacar.
