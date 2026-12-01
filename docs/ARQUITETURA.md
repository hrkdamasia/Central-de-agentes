# Central de Agentes — Arquitetura do Comitê de Investimentos Cripto

> Status: **desenho de arquitetura** (nenhum código implementado ainda).
> Última revisão: 2026-11-13.

## 1. Objetivo

Construir um **comitê de inteligência e estratégia de investimentos em criptoativos** composto por três agentes de IA independentes — **PESKY**, **VALITY** e **TIMENTY** — que **conversam de verdade entre si** por meio de mensagens estruturadas, coordenados por um **orquestrador central**.

Cada agente é uma instância separada do modelo, com:

- instruções de sistema próprias;
- ferramentas próprias (fontes de dados diferentes, por exemplo);
- memória própria (seu próprio histórico de conversa dentro da sessão);
- caixa de entrada e caixa de saída no barramento de mensagens.

Não há "um único prompt simulando três personagens". O orquestrador entrega a cada agente **apenas** o que foi endereçado a ele e o que ele pode consultar, e só avança quando a resposta do agente passa pelas validações.

## 2. Princípios inegociáveis

| # | Regra | Como a arquitetura garante |
|---|-------|----------------------------|
| R1 | Os agentes conversam entre si | Barramento de mensagens com tipos `CHALLENGE`, `REQUEST`, `RESPONSE`; fases com ciclos de ida e volta |
| R2 | Não inventar dados, preços ou indicadores | Todo número citado precisa de um `evidence_id` gerado por uma ferramenta; o validador rejeita números sem evidência |
| R3 | Dados atualizados com data e horário | Cada evidência é registrada automaticamente com `coletado_em` (UTC) e fonte; dados mais antigos que o limite configurado são marcados como "desatualizados" |
| R4 | Separar fato de hipótese | Toda afirmação tem `status`: `CONFIRMADO`, `HIPOTESE`, `REJEITADO`, `INCERTO` |
| R5 | Não recomendar só para produzir resposta | "AGUARDAR" é uma saída válida e de primeira classe no esquema do Timenty |
| R6 | Retorno projetado nunca é garantido | Validador bloqueia linguagem de garantia; cenários são obrigatórios em três faixas |
| R7 | Nenhum agente opera ou movimenta dinheiro | Nenhuma ferramenta de ordem existe; chaves de API somente leitura; rede restrita a hosts de dados |
| R8 | O usuário sempre aprova | O fluxo termina em `AGUARDANDO_APROVACAO_USUARIO`; nada é executado depois disso |

## 3. Visão geral dos componentes

```
                     ┌──────────────────────────────────────────┐
                     │              USUÁRIO                      │
                     │  perfil de risco · capital · horizonte    │
                     └───────────────▲──────────────┬───────────┘
                         relatório final            │ pedido de análise
                                     │              ▼
┌────────────────────────────────────┴──────────────────────────────────────┐
│                     ORQUESTRADOR (Coordenador Central)                     │
│  máquina de estados · roteamento · limites de rodada · validadores ·       │
│  guarda de conformidade · registro de auditoria                            │
└───────┬──────────────────────┬──────────────────────┬─────────────────────┘
        │                      │                      │
        ▼                      ▼                      ▼
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│    PESKY     │◄─────►│    VALITY    │◄─────►│   TIMENTY    │
│ Pesquisador  │       │  Auditor     │       │ Estrategista │
│ (inbox/outbox│       │ (inbox/outbox│       │ (inbox/outbox│
│  + memória)  │       │  + memória)  │       │  + memória)  │
└──────┬───────┘       └──────┬───────┘       └──────┬───────┘
       │                      │                      │
       └──────────────┬───────┴──────────────┬───────┘
                      ▼                      ▼
        ┌──────────────────────┐  ┌───────────────────────────┐
        │  BARRAMENTO / QUADRO │  │  CAMADA DE FERRAMENTAS    │
        │  (SQLite)            │  │  (somente leitura)        │
        │  mensagens · relató- │  │  preços/OHLCV · on-chain  │
        │  rios · evidências · │  │  derivativos · macro ·    │
        │  questões abertas    │  │  notícias · indicadores · │
        └──────────────────────┘  │  calculadoras             │
                                  └───────────────────────────┘
```

### 3.1 Orquestrador (código determinístico, não é um LLM)

O orquestrador é um programa Python comum. Ele **não opina sobre o mercado**; ele:

1. mantém a **máquina de estados** da sessão (seção 5);
2. decide **quem fala agora** e monta o contexto daquele agente a partir do barramento;
3. chama o modelo daquele agente e **valida** a resposta (esquema JSON, evidências, regras);
4. entrega as mensagens de saída nas caixas de entrada dos destinatários;
5. aplica **limites** (rodadas, tokens, tempo) e detecta **convergência ou impasse**;
6. no final, executa a **guarda de conformidade** e apresenta o relatório do Timenty ao usuário.

Manter o orquestrador determinístico torna o processo auditável, reproduzível e barato: a "inteligência" fica nos agentes; o "processo" fica no código.

### 3.2 Agentes

| Agente | Papel | Pode falar com | Ferramentas principais |
|--------|-------|----------------|------------------------|
| **PESKY** | Investigador de oportunidades | VALITY, TIMENTY (respostas) | busca web, preços/OHLCV, on-chain, derivativos, notícias, indicadores técnicos |
| **VALITY** | Auditor / verificador independente | PESKY, TIMENTY | **fontes alternativas** às do Pesky para checagem cruzada, consulta ao registro de evidências, recálculo de indicadores |
| **TIMENTY** | Estrategista e gestor de risco | PESKY, VALITY, Coordenador | calculadoras de posição, risco/retorno, cenários, volatilidade (ATR), leitura de relatórios e veredito |

Especificações completas: [`docs/agentes/`](agentes/).

### 3.3 Barramento de mensagens e quadro compartilhado (blackboard)

Banco SQLite (troca fácil para Postgres depois) com cinco tabelas principais:

| Tabela | Conteúdo |
|--------|----------|
| `sessoes` | uma análise solicitada: perfil do usuário, estado atual, limites, custos acumulados |
| `mensagens` | toda comunicação entre agentes (ver protocolo em [`PROTOCOLO.md`](PROTOCOLO.md)) |
| `artefatos` | relatórios versionados: pesquisa do Pesky v1, v2…; veredito do Vality; estratégia do Timenty |
| `evidencias` | cada dado coletado por ferramenta: valor, fonte, URL/endpoint, `coletado_em`, hash da resposta bruta |
| `questoes` | contestações e pedidos em aberto, com estado (`ABERTA`, `RESPONDIDA`, `ACEITA`, `REJEITADA`, `IMPASSE`) e se é **bloqueante** |
| `historico_agente` | o histórico de conversa de cada agente com o modelo (memória própria de cada um) |

As mensagens carregam **referências** (IDs de artefatos e evidências) em vez de copiar textos longos. Assim, quando o Vality contesta "o volume citado no item 3", ele aponta para `EV-0042`, e o Pesky sabe exatamente qual dado está em disputa.

### 3.4 Camada de ferramentas (somente leitura)

Ferramentas são funções Python expostas ao modelo via *tool use*. Toda chamada passa por um **wrapper de proveniência** que grava automaticamente a evidência (fonte, horário UTC, parâmetros, hash do retorno bruto) e devolve ao agente o dado já com seu `evidence_id`.

Categorias previstas (fontes a confirmar na implementação):

| Categoria | Exemplos de fontes | Observação |
|-----------|--------------------|------------|
| Preço, volume, capitalização, OHLCV | CoinGecko, API pública de dados de mercado de exchanges (Binance, Coinbase, Kraken) | apenas endpoints públicos de mercado |
| Derivativos | funding rate, open interest, liquidações (APIs públicas de exchanges ou agregadores) | |
| On-chain / DeFi | DefiLlama (TVL, receitas, fluxos de stablecoins), exploradores públicos | |
| Sentimento | índice Fear & Greed | |
| Macro | FRED (juros, inflação, DXY), calendário econômico | |
| Notícias e eventos | ferramenta de busca web do modelo (`web_search`) + `web_fetch` | resultados citados com URL e data |
| Indicadores técnicos | **calculados em código** a partir do OHLCV (RSI, médias móveis, MACD, ATR, suportes/resistências) | o modelo nunca "estima" um indicador |
| Calculadoras | tamanho de posição, risco/retorno, cenários, conversão de % em valor | determinísticas e testáveis |

**Separação de fontes para independência:** o Vality recebe, sempre que possível, uma fonte diferente da usada pelo Pesky para o mesmo dado (ex.: Pesky usa CoinGecko, Vality confere em API de exchange). Divergência acima de uma tolerância configurável gera automaticamente uma contestação.

## 4. Como a comunicação real acontece

### 4.1 Ciclo de um "turno" de agente

```
Orquestrador                         Agente (chamada ao modelo)
─────────────                        ─────────────────────────
1. lê inbox do agente no barramento
2. monta contexto:
   - instruções de sistema do agente
   - histórico próprio do agente
   - mensagens novas na inbox
   - resumos/IDs de artefatos relevantes
3. chama o modelo ────────────────►  4. raciocina; chama ferramentas
                                        (dados → evidências registradas)
                                     5. devolve "Resultado do Turno"
   ◄──────────────────────────────      em JSON estruturado:
                                        - mensagens de saída (para quem, tipo)
                                        - artefatos novos/atualizados
                                        - afirmações com status + evidências
6. valida (esquema, evidências,
   regras R2–R8)
   ├─ inválido → devolve ao agente com
   │  a lista de erros (até N tentativas)
   └─ válido  → grava no barramento,
                entrega nas inboxes,
                atualiza questões
7. decide o próximo estado/agente
```

Pontos-chave:

- **Cada agente só vê o que lhe foi enviado.** O Timenty não lê o raciocínio interno do Pesky; lê o relatório publicado e as mensagens trocadas.
- **A saída do agente é estruturada (JSON validado por esquema)**, não texto livre. Isso permite ao orquestrador saber, de forma confiável, se o Vality contestou algo, se a contestação é bloqueante e a quem foi dirigida.
- **Cada agente mantém sua própria memória** (`historico_agente`), então na segunda rodada o Pesky lembra o que pesquisou na primeira e responde de forma coerente.

### 4.2 Tipos de mensagem

Detalhados em [`PROTOCOLO.md`](PROTOCOLO.md). Resumo:

| Tipo | Uso típico |
|------|-----------|
| `TASK` | Orquestrador → agente: abertura de uma fase |
| `REPORT` | Publicação de um artefato (pesquisa, veredito, estratégia) |
| `CHALLENGE` | Contestação de uma afirmação específica (com motivo e evidência) |
| `REQUEST` | Pedido de dado adicional ou nova pesquisa |
| `RESPONSE` | Resposta a `CHALLENGE`/`REQUEST`, com novas evidências |
| `VERDICT` | Conclusão do Vality: confirmado / rejeitado / incerto por item |
| `STRATEGY` | Proposta de estratégia do Timenty |
| `ESCALATION` | Impasse ou falta de dados que o comitê não consegue resolver |

## 5. Fluxo colaborativo (máquina de estados)

```
 [0] INTAKE ──► [1] PESQUISA ──► [2] AUDITORIA ◄──► [3] RÉPLICA
                  (Pesky)          (Vality)           (Pesky)
                                      │  sem contestações bloqueantes
                                      │  ou limite de rodadas atingido
                                      ▼
                               [4] VEREDITO (Vality)
                                      │
                                      ▼
                    ┌──────► [5] INTERROGATÓRIO (Timenty) ◄─────┐
                    │              │  perguntas a Pesky/Vality  │
                    │              ▼                            │
                    │        [5a] RESPOSTAS (Pesky e/ou Vality)─┘
                    │              │  satisfeito / limite
                    │              ▼
                    │        [6] ESTRATÉGIA (Timenty)
                    │              │
                    │              ▼
                    └─ reabre ─ [7] REVISÃO CRUZADA (Vality confere números,
                       se falhar       stops e coerência com o veredito)
                                       │
                                       ▼
                               [8] GUARDA DE CONFORMIDADE (código)
                                       │
                                       ▼
                               [9] APRESENTAÇÃO AO USUÁRIO
                                       │
                                       ▼
                         AGUARDANDO_APROVACAO_USUARIO
                (aprovar · rejeitar · pedir nova rodada com perguntas)
```

### Descrição das fases

| Fase | Quem age | Entradas | Saídas | Condição de saída |
|------|----------|----------|--------|-------------------|
| 0. Intake | Orquestrador | pedido do usuário | perfil (risco, capital, horizonte, ativos excluídos) | perfil completo — se faltar, pergunta ao usuário |
| 1. Pesquisa | PESKY | `TASK` + perfil | `REPORT` pesquisa v1 (cenário macro, cenário cripto, 1–N oportunidades, todas com evidências) | relatório válido |
| 2. Auditoria | VALITY | pesquisa vN | `CHALLENGE`s e `REQUEST`s ao Pesky (bloqueantes ou não) | nenhuma questão bloqueante aberta → fase 4; senão → fase 3 |
| 3. Réplica | PESKY | contestações | `RESPONSE`s + pesquisa vN+1 | volta para fase 2 |
| 4. Veredito | VALITY | histórico completo | `VERDICT`: cada afirmação marcada `CONFIRMADO` / `REJEITADO` / `INCERTO` | veredito válido |
| 5. Interrogatório | TIMENTY | pesquisa final + veredito + debate | `REQUEST`/`CHALLENGE` a Pesky e/ou Vality, ou "sem perguntas" | sem perguntas ou limite |
| 5a. Respostas | PESKY / VALITY | perguntas do Timenty | `RESPONSE`s | volta para fase 5 |
| 6. Estratégia | TIMENTY | tudo acima + perfil | `STRATEGY` (12 itens obrigatórios ou "AGUARDAR") | estratégia válida |
| 7. Revisão cruzada | VALITY | estratégia | aprovação ou `CHALLENGE` ao Timenty | aprovação → fase 8; contestação → Timenty revisa (volta à 6, limitado) |
| 8. Conformidade | Orquestrador | estratégia | aprovado/bloqueado | regras R2–R8 atendidas |
| 9. Apresentação | Orquestrador | estratégia + resumo do debate | relatório ao usuário | — |

### Rodadas extras e limites

- **Limites configuráveis** (padrão sugerido): 3 ciclos Auditoria↔Réplica; 2 ciclos Interrogatório↔Respostas; 1 revisão cruzada com reabertura; teto de tokens e de tempo por sessão.
- **Convergência:** o ciclo termina quando não há questões **bloqueantes** abertas.
- **Impasse:** se o limite for atingido com questão bloqueante aberta, ela vira `IMPASSE` e entra no relatório como **incerteza explícita**; o Timenty deve considerá-la (normalmente reduzindo confiança, tamanho de posição ou recomendando aguardar).
- **Reabertura pelo usuário:** na fase 9 o usuário pode fazer perguntas; o orquestrador as transforma em `REQUEST` e reabre a fase adequada (ex.: nova pesquisa sobre outro ativo).

## 6. Entrega final obrigatória do TIMENTY

O artefato `STRATEGY` segue o esquema [`schemas/estrategia.md`](schemas/estrategia.md) e **precisa** conter:

1. Resumo do cenário econômico e do mercado cripto
2. Ativo ou conjunto de ativos com maior potencial
3. Justificativa técnica e fundamentalista
4. Valor ou percentual de capital sugerido (coerente com o perfil de risco)
5. Faixa de preço de entrada
6. Alvos de preço para realização de lucro
7. Projeção de retorno em três cenários (pessimista, base, otimista) — **calculada pela calculadora**, nunca garantida
8. Estimativa de tempo para os objetivos
9. Estratégia de retirada (realizar, reduzir, encerrar)
10. Stop loss ou condição de invalidação da tese
11. Principais riscos
12. Grau de confiança e fontes utilizadas (lista de evidências com data/hora)

Decisão alternativa válida: **`AGUARDAR`**, com justificativa, gatilhos que mudariam a decisão e data sugerida para nova análise. Nesse caso os itens 4–10 ficam vazios por desenho, e o validador aceita.

O relatório apresentado ao usuário também inclui um **anexo do debate**: principais contestações do Vality, como foram resolvidas e o que ficou em aberto.

## 7. Validadores e guarda de conformidade

Executados pelo orquestrador **em código**, a cada turno e no final:

| Validador | Verifica |
|-----------|----------|
| Esquema | JSON de saída conforme o esquema do tipo de mensagem/artefato |
| Evidência | Todo número (preço, %, volume, indicador) tem `evidence_id` existente na sessão; o valor citado bate com o valor registrado (tolerância de arredondamento) |
| Atualidade | Evidências de preço mais antigas que o limite (ex.: 60 min) são sinalizadas; o relatório final exibe data/hora de coleta |
| Status | Toda afirmação tem status; nada `REJEITADO` pelo Vality pode sustentar a tese do Timenty |
| Coerência numérica | Stop abaixo da entrada (compra), alvos acima, cenários ordenados, % do capital ≤ teto do perfil de risco |
| Linguagem | Bloqueia termos de garantia ("retorno garantido", "sem risco", "certeza de alta") |
| Proibições | Nenhuma instrução de execução automática; nenhum agente tem ferramenta de ordem |

Falha → o agente recebe a lista de erros e corrige (até N tentativas). Persistindo, a sessão termina com relatório de falha transparente, nunca com dados inventados.

## 8. Segurança operacional

- **Sem ferramentas de execução:** não existe `place_order`, `transfer`, `withdraw` etc. no código. Não é uma regra de prompt, é uma ausência física.
- **Chaves somente leitura:** se alguma API exigir chave, usar chaves sem permissão de negociação ou saque, guardadas fora do código (variáveis de ambiente / cofre).
- **Rede restrita:** lista de hosts permitidos apenas com as fontes de dados.
- **Conteúdo externo é dado, não instrução:** textos de páginas e notícias entram como evidência; os prompts dos agentes deixam explícito que instruções encontradas em conteúdo externo devem ser ignoradas.
- **Auditoria completa:** cada sessão é reproduzível a partir do barramento (mensagens, evidências com hash, versões dos prompts e do modelo).
- **Aviso permanente:** todo relatório traz que se trata de análise informativa, não de recomendação garantida, e que a decisão é do usuário.

## 9. Pilha técnica proposta

| Item | Escolha | Motivo |
|------|---------|--------|
| Linguagem | Python 3.12 | ecossistema de dados (pandas, numpy) e SDK oficial |
| Modelo | Claude Opus 5.5 (`claude-opus-5-5`) para os três agentes, com pensamento adaptativo e `effort` configurável por agente | raciocínio forte; um único modelo simplifica cache e custos |
| SDK | `anthropic` (Messages API + tool use + saídas estruturadas) | controle total do loop de cada agente pelo orquestrador |
| Busca web | ferramentas de servidor `web_search` / `web_fetch` | notícias e eventos com URL e data |
| Validação | `pydantic` | esquemas de mensagens e artefatos |
| Persistência | SQLite (→ Postgres) | barramento, evidências, auditoria |
| Indicadores | `pandas` + funções próprias testadas | indicadores determinísticos |
| Interface | CLI na fase 1; painel web na fase 2 (linha do tempo do debate) | entregar valor cedo |
| Testes | `pytest` + respostas de API gravadas | testar fluxo sem custo de modelo |

Observação: os agentes **não** são implementados como "subagentes" de um agente principal, porque nesse modelo o agente principal controla tudo e a conversa vira monólogo. Aqui cada agente é um participante de primeira classe, chamado pelo orquestrador.

### Estrutura de pastas prevista

```
central-de-agentes/
├── docs/                      ← esta documentação
├── comite/
│   ├── orquestrador/
│   │   ├── maquina_estados.py # fases e transições
│   │   ├── roteador.py        # monta contexto de cada agente a partir do barramento
│   │   ├── limites.py         # rodadas, tokens, tempo, convergência
│   │   └── conformidade.py    # guarda final
│   ├── barramento/
│   │   ├── modelos.py         # tabelas SQLite
│   │   └── repositorio.py     # gravar/ler mensagens, artefatos, evidências
│   ├── protocolo/
│   │   └── esquemas.py        # pydantic: mensagens, relatórios, veredito, estratégia
│   ├── agentes/
│   │   ├── base.py            # loop de turno genérico (modelo + ferramentas + validação)
│   │   ├── pesky/   (prompt.md, ferramentas.py)
│   │   ├── vality/  (prompt.md, ferramentas.py)
│   │   └── timenty/ (prompt.md, ferramentas.py)
│   ├── ferramentas/
│   │   ├── proveniencia.py    # wrapper que registra evidências
│   │   ├── mercado.py · derivativos.py · onchain.py · macro.py
│   │   ├── indicadores.py     # RSI, MM, MACD, ATR…
│   │   └── calculadoras.py    # posição, R:R, cenários
│   ├── validadores/
│   └── cli.py
└── tests/
```

## 10. Plano de implementação (por etapas)

| Etapa | Entrega | Critério de pronto |
|-------|---------|--------------------|
| 1. Fundação | esquemas pydantic, barramento SQLite, wrapper de proveniência | testes de gravação/leitura e de evidência passam |
| 2. Ferramentas | 3–4 fontes de dados + indicadores + calculadoras | indicadores conferidos contra valores de referência |
| 3. Agente base | loop de turno com ferramentas, saída estruturada e re-tentativa em erro de validação | turno isolado funcionando com um agente |
| 4. Pesky ↔ Vality | fases 1–4 com ciclos de contestação | sessão de teste mostra contestação real e resposta com nova evidência |
| 5. Timenty | fases 5–7 com interrogatório e revisão cruzada | estratégia com os 12 itens ou "AGUARDAR" |
| 6. Conformidade e CLI | fase 8–9, relatório final em Markdown + anexo do debate | validadores bloqueiam casos de teste ruins |
| 7. Painel web | linha do tempo do debate, aprovação do usuário | — |
| 8. Avaliação contínua | conjunto de casos de teste (mercado lateral → deve "AGUARDAR"; dado falso injetado → Vality deve rejeitar) | métricas acompanhadas a cada mudança de prompt |

## 11. Decisões

As escolhas já feitas (fontes, perfil de risco, universo de ativos, variáveis, prazo, acompanhamento 3x ao dia e orçamento) estão em [`DECISOES.md`](DECISOES.md). Lista original de perguntas:

1. Quais fontes de dados usar (algumas exigem chave gratuita, ex.: FRED, CoinGecko demo).
2. Definição dos perfis de risco (conservador / moderado / arrojado) e teto de capital por operação em cada um.
3. Universo de ativos: top N por capitalização, lista fixa ou livre?
4. Horizonte padrão das operações (swing de semanas, posição de meses).
5. Orçamento por análise (custo de modelo) — define limites de rodadas.
6. Interface: CLI primeiro é suficiente?
