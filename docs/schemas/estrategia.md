# Esquema do artefato STRATEGY (entrega final do TIMENTY)

```json
{
  "decisao": "OPERAR | AGUARDAR",
  "data_analise": "2026-11-13T15:10:00Z",
  "perfil_usuario": {"risco": "moderado", "capital_total": 10000, "moeda": "USD", "horizonte": "1-3 meses"},

  "1_cenario": {
    "macro": "texto com afirmações referenciadas",
    "cripto": "texto com afirmações referenciadas",
    "afirmacoes": ["AF-…"]
  },

  "2_ativos": [{"simbolo": "XYZ", "nome": "…", "peso_na_posicao_pct": 100}],

  "3_justificativa": {
    "tecnica": [{"afirmacao": "AF-…", "status": "CONFIRMADO"}],
    "fundamentalista": [{"afirmacao": "AF-…", "status": "CONFIRMADO"}],
    "hipoteses_assumidas": ["AF-…"]
  },

  "4_alocacao": {"percentual_capital": 5.0, "valor": 500.0, "racional": "teto do perfil moderado = 8%; reduzido por 2 itens INCERTOS"},

  "5_entrada": {"faixa_min": 0.0, "faixa_max": 0.0, "preco_referencia": {"valor": 0.0, "evidencia": "EV-…"}, "forma": "escalonada em 2 ordens"},

  "6_alvos": [
    {"preco": 0.0, "realizar_pct_posicao": 40},
    {"preco": 0.0, "realizar_pct_posicao": 40}
  ],

  "7_cenarios": {
    "pessimista": {"retorno_pct": -0.0, "premissas": "…"},
    "base": {"retorno_pct": 0.0, "premissas": "…"},
    "otimista": {"retorno_pct": 0.0, "premissas": "…"},
    "calculado_por": "calculadoras.cenarios",
    "aviso": "Projeções não são garantidas."
  },

  "8_prazo": {"estimativa": "4–8 semanas", "base": "…"},

  "9_saida": {
    "realizar_lucro": "…",
    "reduzir_posicao": "…",
    "encerrar": "…"
  },

  "10_invalidacao": {"stop_loss": 0.0, "condicao_tese": "fechamento diário abaixo de …", "perda_maxima_valor": 0.0},

  "11_riscos": [{"risco": "…", "probabilidade": "média", "impacto": "alto", "mitigacao": "…"}],

  "12_confianca_fontes": {
    "grau": "BAIXO | MEDIO | ALTO",
    "motivo": "…",
    "itens_incertos": ["AF-…"],
    "impasses": ["Q-…"],
    "fontes": [{"evidencia": "EV-…", "fonte": "…", "coletado_em": "…"}]
  },

  "se_aguardar": {
    "motivo": "…",
    "gatilhos_para_reavaliar": ["…"],
    "nova_analise_sugerida_em": "2026-11-20"
  },

  "aviso_legal": "Análise informativa. Não é garantia de retorno. Nenhuma operação foi ou será executada pelos agentes; a decisão é do usuário."
}
```

Regras de validação específicas:

- `decisao = AGUARDAR` → itens 4–10 podem ficar nulos; `se_aguardar` obrigatório.
- `decisao = OPERAR` → itens 1–12 obrigatórios; `se_aguardar` nulo.
- `4_alocacao.percentual_capital` ≤ teto do perfil de risco.
- `perda_maxima_valor` = valor × distância até o stop — recalculado pelo validador.
- Cenários ordenados: pessimista < base < otimista.
- Nenhuma afirmação `REJEITADA` pode aparecer em `3_justificativa`.
