"""Linha de comando.

    python -m comite checar                 # checagem completa + envio
    python -m comite checar --sem-envio     # só gera o relatório
    python -m comite carteira mostrar
    python -m comite carteira comprar BTC --valor 15 --stop 300000 --alvo 360000
    python -m comite carteira vender <id> [--fracao 0.5] [--motivo "alvo 1"]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import config as cfg
from .carteira import Carteira, RegraViolada
from .evidencias import RegistroEvidencias, agora_utc
from .fontes import coingecko
from .http import ErroFonte
from .monitor import executar_checagem
from .notificacao import enviar
from .formato import brl as _brl, pct
from .relatorio import markdown_completo, mensagem_curta


def _registro(config: dict, rotulo: str) -> RegistroEvidencias:
    pasta = cfg.caminho_projeto(config["caminhos"]["evidencias"])
    return RegistroEvidencias(pasta / f"{agora_utc():%Y%m%d_%H%M%S}_{rotulo}.db")


def cmd_checar(args: argparse.Namespace, config: dict) -> int:
    carteira = Carteira.carregar(cfg.caminho_projeto(config["caminhos"]["carteira"]))
    registro = _registro(config, "checagem")
    rel = executar_checagem(config, carteira, registro, incluir_radar=not args.sem_radar)
    fuso = cfg.fuso(config)
    pasta = cfg.caminho_projeto(config["caminhos"]["relatorios"])
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / f"{rel.gerado_em.astimezone(fuso):%Y-%m-%d_%H%M}_checagem.md"
    arquivo.write_text(markdown_completo(rel, registro, fuso), encoding="utf-8")
    texto = mensagem_curta(rel, fuso)
    if args.sem_envio:
        print(texto)
    else:
        canal = enviar(texto)
        print(f"[enviado via {canal}]", file=sys.stderr)
    print(f"[relatório completo: {arquivo}]", file=sys.stderr)
    return 0


def _preco_atual(registro: RegistroEvidencias, cid: str) -> tuple[float, str]:
    col = coingecko.precos(registro, [cid], solicitado_por="USUARIO")
    if cid not in col.valor or "brl" not in col.valor[cid]:
        raise ErroFonte(f"CoinGecko não retornou preço para '{cid}'")
    return col.valor[cid]["brl"], col.evidencia_id


def _ids_conhecidos(config: dict) -> dict[str, str]:
    return {a["simbolo"]: a["coingecko_id"] for a in config["ativos_nucleo"]}


def cmd_carteira(args: argparse.Namespace, config: dict) -> int:
    caminho = cfg.caminho_projeto(config["caminhos"]["carteira"])
    carteira = Carteira.carregar(caminho)
    perfil = config["perfil"]
    registro = _registro(config, "carteira")

    if args.acao == "mostrar":
        ids = [p.coingecko_id for p in carteira.posicoes]
        precos = {}
        if ids:
            col = coingecko.precos(registro, ids, solicitado_por="USUARIO")
            precos = {k: v["brl"] for k, v in col.valor.items() if "brl" in v}
        print(f"Modo: {carteira.modo} · capital inicial {_brl(carteira.capital_inicial)} · "
              f"caixa {_brl(carteira.caixa)}")
        for p in carteira.posicoes:
            atual = precos.get(p.coingecko_id)
            extra = (f" · agora {_brl(p.valor_atual(atual))} ({pct(p.resultado_pct(atual))})"
                     if atual else " · preço atual indisponível")
            print(f"  [{p.id}] {p.simbolo} entrada {_brl(p.preco_entrada_brl)} · "
                  f"investido {_brl(p.valor_investido_brl)} · stop {_brl(p.stop_brl)} · "
                  f"alvos {', '.join(_brl(a) for a in p.alvos_brl)}{extra}")
        if len(precos) == len(ids):
            pat = carteira.patrimonio(precos)
            print(f"Patrimônio: {_brl(pat)} · abaixo do pico {pct(carteira.queda_do_pico_pct(pat), False)}")
        return 0

    try:
        if args.acao == "comprar":
            simbolo = args.simbolo.upper()
            cid = args.coingecko_id or _ids_conhecidos(config).get(simbolo)
            if not cid:
                raise RegraViolada(f"informe --coingecko-id para {simbolo}")
            preco, ev = _preco_atual(registro, cid)
            precos = {cid: preco}
            for p in carteira.posicoes:
                if p.coingecko_id not in precos:
                    precos[p.coingecko_id] = _preco_atual(registro, p.coingecko_id)[0]
            pos = carteira.comprar(simbolo=simbolo, coingecko_id=cid, valor_brl=args.valor,
                                   preco_brl=preco, stop_brl=args.stop, alvos_brl=args.alvo,
                                   perfil=perfil, evidencia_preco=ev, precos_brl=precos,
                                   nota=args.nota or "")
            print(f"Compra SIMULADA registrada [{pos.id}]: {pos.quantidade:.8f} {simbolo} "
                  f"a {_brl(preco)} (evidência {ev}).")
        else:  # vender
            pos = next((p for p in carteira.posicoes if p.id == args.posicao_id), None)
            if pos is None:
                raise RegraViolada(f"posição {args.posicao_id} não encontrada")
            preco, ev = _preco_atual(registro, pos.coingecko_id)
            recebido = carteira.vender(posicao_id=pos.id, preco_brl=preco, perfil=perfil,
                                       evidencia_preco=ev, fracao=args.fracao,
                                       motivo=args.motivo or "")
            print(f"Venda SIMULADA: recebido {_brl(recebido)} a {_brl(preco)} (evidência {ev}).")
    except (RegraViolada, ErroFonte) as erro:
        print(f"Operação recusada: {erro}", file=sys.stderr)
        return 2

    precos = {}
    for p in carteira.posicoes:
        precos[p.coingecko_id] = _preco_atual(registro, p.coingecko_id)[0]
    carteira.atualizar_pico(carteira.patrimonio(precos))
    carteira.salvar(caminho)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="comite", description="Central de Agentes")
    parser.add_argument("--config", type=Path, default=None)
    sub = parser.add_subparsers(dest="comando", required=True)

    p_chk = sub.add_parser("checar", help="checagem de mercado e carteira (sem IA)")
    p_chk.add_argument("--sem-envio", action="store_true", help="não enviar notificação")
    p_chk.add_argument("--sem-radar", action="store_true", help="só núcleo e carteira")

    p_cart = sub.add_parser("carteira", help="carteira simulada")
    s = p_cart.add_subparsers(dest="acao", required=True)
    s.add_parser("mostrar")
    c = s.add_parser("comprar")
    c.add_argument("simbolo")
    c.add_argument("--valor", type=float, required=True, help="valor em R$")
    c.add_argument("--stop", type=float, required=True, help="preço de stop em R$")
    c.add_argument("--alvo", type=float, action="append", required=True, help="alvo em R$ (repita)")
    c.add_argument("--coingecko-id")
    c.add_argument("--nota")
    v = s.add_parser("vender")
    v.add_argument("posicao_id")
    v.add_argument("--fracao", type=float, default=1.0)
    v.add_argument("--motivo")

    args = parser.parse_args(argv)
    config = cfg.carregar(args.config)
    if args.comando == "checar":
        return cmd_checar(args, config)
    return cmd_carteira(args, config)


if __name__ == "__main__":
    raise SystemExit(main())
