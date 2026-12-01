# Decisões de configuração (versão 1)

Registro das escolhas feitas com o usuário em 2026-12-01. Os valores marcados como **padrão proposto** podem ser ajustados.

## 1. Fontes de dados (padrão proposto: todas gratuitas)

| Fonte | O que fornece | Usado por |
|-------|---------------|-----------|
| CoinGecko | preço, volume, capitalização, ranking, histórico | Pesky |
| APIs públicas de mercado de exchanges (Binance, Coinbase, Kraken; Mercado Bitcoin para preço em BRL) | preço em tempo real, candles, book de ofertas, funding, open interest | Pesky e Vality (checagem cruzada) |
| DefiLlama | TVL, receitas de protocolos, stablecoins, desbloqueios de tokens | Pesky e Vality |
| Fear & Greed Index (alternative.me) | sentimento do mercado | Pesky |
| FRED (Federal Reserve de St. Louis) | juros dos EUA, inflação, dólar | Pesky |
| Busca web | notícias, regulação, eventos, fluxos de ETFs | Pesky e Vality |

Somente endpoints públicos de leitura. Nenhuma chave com permissão de negociação ou saque.

## 2. Perfil de risco: "Iniciante — capital pequeno, crescimento gradual"

| Parâmetro | Padrão proposto |
|-----------|-----------------|
| Capital do comitê | valor informado pelo usuário (dinheiro que pode perder sem afetar a vida) |
| Pré-requisito recomendado | reserva de emergência fora do comitê |
| Risco máximo por operação | **2% do capital** (perda se o stop for atingido) |
| Tamanho máximo de uma posição | 25% do capital em BTC/ETH; 15% em grandes; 10% em médias |
| Distribuição máxima por camada | Núcleo ≥ 50% · Grandes ≤ 35% · Médias ≤ 15% · Especulativas 0% |
| Operações abertas ao mesmo tempo | no máximo 3 |
| Caixa mínimo (em stablecoin/real) | 20% |
| Freio de perda | se o capital cair 10% do pico, o comitê só recomenda AGUARDAR até nova revisão com o usuário |
| Alavancagem, futuros, empréstimos | **proibidos** |
| Crescimento | lucros realizados entram no capital; o tamanho das posições cresce junto com o capital, não com aportes impulsivos |

## 3. Universo de ativos: aberto, com filtros

Camadas:

- **Núcleo:** BTC, ETH.
- **Grandes:** top 20 por capitalização (excluindo stablecoins e tokens embrulhados).
- **Médias:** posições 21–100 que passem nos filtros.
- **Especulativas** (memecoins, fora do top 100, lançamentos recentes): **fora** para o perfil iniciante.

Filtros eliminatórios:

- volume diário ≥ US$ 50 milhões (médias) / US$ 200 milhões (grandes);
- listado em pelo menos 2 exchanges grandes, incluindo uma acessível ao usuário;
- mais de 12 meses de histórico de negociação;
- sem desbloqueio de tokens acima de 2% da oferta circulante nos próximos 30 dias;
- sem incidente grave recente (hack, depeg, processo regulatório central) não resolvido.

## 4. Variáveis analisadas

| Grupo | Variáveis |
|-------|-----------|
| Macro | juros dos EUA e expectativas do Fed, índice do dólar (DXY), fluxos de ETFs de BTC/ETH, liquidez global, calendário econômico |
| Estrutura do mercado cripto | dominância do BTC, capitalização total, oferta de stablecoins, Fear & Greed |
| Tendência | médias móveis 20/50/200, máximas e mínimas, suporte e resistência |
| Momento | RSI, MACD, força relativa contra o BTC |
| Volatilidade | ATR (usado no cálculo do stop), amplitude histórica |
| Volume e liquidez | volume vs. média de 30 dias, profundidade do book a ±2% |
| Derivativos | funding rate, open interest, liquidações (indicam alavancagem excessiva) |
| On-chain e fundamentos | TVL, receita/taxas, endereços ativos, fluxos para exchanges |
| Tokenomics | oferta circulante vs. total, relação FDV/capitalização, desbloqueios, inflação do token |
| Eventos | atualizações de rede, listagens, regulação, notícias relevantes |

## 5. Prazo e acompanhamento

- Estilo padrão: **swing trade**, operações de **2 a 8 semanas**, decididas em gráfico diário com refinamento no de 4 horas.
- Teto de 3 meses por operação; após isso, reavaliação obrigatória da tese.
- Day trade (entrar e sair no mesmo dia) fora do escopo do perfil iniciante.
- **Acompanhamento 3 vezes ao dia** (horário de Brasília, sugestão): **08:30**, **15:30** (abertura do mercado americano) e **21:30**.
  - Checagem leve: preços das posições, distância até stop e alvos, notícias urgentes, sentimento.
  - Escala para análise completa do comitê só quando houver gatilho (stop/alvo próximo, notícia relevante, mudança de tendência).
- Análise completa do comitê (busca de novas oportunidades): 1 vez por semana ou por gatilho.
- Envio: notificação no app com resumo curto; relatório completo disponível para leitura.

## 6. Orçamento de uso do modelo (estimativa a confirmar)

| Item | Estimativa por execução |
|------|-------------------------|
| Análise completa do comitê | US$ 1,50 a 5,00 |
| Checagem leve | US$ 0,10 a 0,40 |
| Mês típico (3 checagens/dia + 4–6 análises completas) | US$ 20 a 60 |

Será medido nas primeiras execuções reais e ajustado (cache de prompts, menos rodadas, modelo mais barato nas checagens leves).
