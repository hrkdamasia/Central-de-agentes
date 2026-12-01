"""Formatação do relatório: mensagem curta (celular) e Markdown completo (arquivo)."""

from __future__ import annotations

from datetime import tzinfo

from .evidencias import RegistroEvidencias
from .formato import brl as _brl, pct as _pct
from .monitor import AtivoMonitorado, Relatorio

TENDENCIA = {"alta": "alta", "baixa": "baixa", "correcao": "correção",
             "recuperacao": "recuperação", "lateral": "lateral", "sem_dados": "sem dados"}
ICONE = {"ALTA": "[!!]", "MEDIA": "[!]", "INFO": "[i]"}
AVISO = ("Análise informativa e automatizada, sem garantia de retorno. "
         "Nenhuma operação é executada pelo sistema; a decisão é sempre sua.")




def _usd(v: float | None) -> str:
    if v is None:
        return "n/d"
    if v >= 100:
        return f"{v:,.0f}"
    if v >= 1:
        return f"{v:,.2f}"
    return f"{v:.4g}"


def _num(v: float | None, casas: int = 0) -> str:
    return "n/d" if v is None else f"{v:.{casas}f}"


def _linha_ativo(a: AtivoMonitorado) -> str:
    t = a.tecnico or {}
    return (f"{a.simbolo}: {_brl(a.preco_brl)} ({_pct(a.variacao_24h_pct)} 24h) · "
            f"tendência {TENDENCIA.get(t.get('tendencia'), 'n/d')} · RSI {_num(t.get('rsi14'))}")


def mensagem_curta(rel: Relatorio, fuso: tzinfo) -> str:
    hora = rel.gerado_em.astimezone(fuso).strftime("%d/%m %H:%M")
    linhas = [f"Central de Agentes — checagem {hora} (Brasília)", ""]
    if rel.sentimento:
        linhas.append(f"Sentimento: {rel.sentimento['valor']}/100 "
                      f"({rel.sentimento['classificacao']})")
    for a in rel.nucleo:
        linhas.append(_linha_ativo(a))
    linhas.append("")
    if rel.posicoes:
        linhas.append("Carteira simulada:")
        for p in rel.posicoes:
            linhas.append(f"  {p.simbolo}: {_brl(p.valor_atual_brl)} ({_pct(p.resultado_pct)}) "
                          f"· stop {_brl(p.stop_brl)}")
    linhas.append(f"Patrimônio simulado: {_brl(rel.patrimonio_brl)} · caixa {_brl(rel.caixa_brl)}")
    linhas.append("")
    importantes = [a for a in rel.alertas if a.nivel in ("ALTA", "MEDIA")]
    if importantes:
        linhas.append("Alertas:")
        linhas += [f"{ICONE[a.nivel]} {a.mensagem}" for a in importantes[:8]]
    else:
        linhas.append("Sem alertas importantes.")
    if rel.acionar_comite:
        linhas += ["", "-> Situação pede análise do comitê."]
    linhas += ["", AVISO]
    return "\n".join(linhas)


def markdown_completo(rel: Relatorio, registro: RegistroEvidencias, fuso: tzinfo) -> str:
    local = rel.gerado_em.astimezone(fuso)
    md = [f"# Checagem de mercado — {local:%d/%m/%Y %H:%M} (Brasília)",
          f"_Gerado em {rel.gerado_em.isoformat()} (UTC). Sem uso de IA._", ""]

    md += ["## Alertas", ""]
    if rel.alertas:
        md += [f"- **{a.nivel}** · {a.mensagem}"
               + (f" _(evidências: {', '.join(e for e in a.evidencias if e)})_"
                  if any(a.evidencias) else "") for a in rel.alertas]
    else:
        md.append("- Nenhum alerta.")
    md.append(f"\n**Acionar comitê:** {'sim' if rel.acionar_comite else 'não'}\n")

    if rel.sentimento:
        s = rel.sentimento
        md += ["## Sentimento", "",
               f"Fear & Greed: **{s['valor']}** ({s['classificacao']})"
               + (f", anterior {s['valor_anterior']}" if "valor_anterior" in s else "")
               + f" — `{s['evidencia']}`", ""]

    def tabela(titulo: str, ativos: list[AtivoMonitorado]) -> list[str]:
        if not ativos:
            return []
        out = [f"## {titulo}", "",
               "| Ativo | Preço | 24h | Tendência | RSI14 | MM50 (US$) | MM200 (US$) | ATR % | Vol/média30 | Evidências |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for a in ativos:
            t = a.tecnico or {}
            out.append(f"| {a.simbolo} | {_brl(a.preco_brl)} | {_pct(a.variacao_24h_pct)} | "
                       f"{TENDENCIA.get(t.get('tendencia'), 'n/d')} | {_num(t.get('rsi14'))} | "
                       f"{_usd(t.get('mm50'))} | {_usd(t.get('mm200'))} | "
                       f"{_num(t.get('atr_pct'), 1)} | {_num(t.get('volume_vs_media30'), 2)} | "
                       f"{', '.join(f'`{e}`' for e in a.evidencias)} |")
        return out + [""]

    md += tabela("Núcleo", rel.nucleo)
    md += tabela("Radar (grandes aprovadas nos filtros — não é recomendação)", rel.radar)

    md += ["## Carteira simulada", ""]
    if rel.posicoes:
        md += ["| Ativo | Preço atual | Valor | Resultado | Stop | Alvos |", "|---|---|---|---|---|---|"]
        md += [f"| {p.simbolo} | {_brl(p.preco_brl)} | {_brl(p.valor_atual_brl)} | "
               f"{_pct(p.resultado_pct)} | {_brl(p.stop_brl)} | "
               f"{', '.join(_brl(x) for x in p.alvos_brl)} |" for p in rel.posicoes]
    else:
        md.append("Nenhuma posição aberta.")
    md += ["", f"Patrimônio: {_brl(rel.patrimonio_brl)} · Caixa: {_brl(rel.caixa_brl)} · "
               f"Abaixo do pico: {_num(rel.queda_do_pico_pct, 1)}%", ""]

    if rel.falhas:
        md += ["## Falhas de coleta", ""] + [f"- {f}" for f in rel.falhas] + [""]
    if rel.excluidos_universo:
        md += ["## Fora do universo nesta checagem", ""]
        md += [f"- `{cid}`: {motivo}" for cid, motivo in rel.excluidos_universo] + [""]
        md += ["_Filtro de desbloqueio de tokens ainda não automatizado (previsto para as "
               "próximas etapas)._", ""]

    md += ["## Fontes (registro de evidências)", "",
           "| ID | Fonte | Ferramenta | Coletado em (UTC) | Hash |", "|---|---|---|---|---|"]
    md += [f"| `{e.id}` | {e.fonte} | {e.ferramenta} | {e.coletado_em.isoformat()} | "
           f"`{e.hash_resposta[:19]}…` |" for e in registro.listar()]
    md += ["", f"> {AVISO}", ""]
    return "\n".join(md)
