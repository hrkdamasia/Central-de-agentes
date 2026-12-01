from datetime import datetime, timedelta, timezone

from comite.carteira import Carteira
from comite.evidencias import RegistroEvidencias
from comite.fontes import binance, coingecko, kraken, sentimento
from comite.http import ErroFonte
from comite.modelos import Coletado
from comite.monitor import Fontes, executar_checagem
from comite.relatorio import markdown_completo, mensagem_curta

AGORA = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)


def fontes_falsas(fixture_json, precos_override=None, falhar=()):
    def reg(registro, nome, valor):
        ev = registro.registrar(ferramenta=nome, fonte=nome, endpoint="fixture",
                                parametros={}, valor="fixture", resposta_bruta=b"x")
        return Coletado(valor, ev.id, nome, ev.coletado_em)

    def precos(registro, ids, **_):
        if "precos" in falhar:
            raise ErroFonte("fora do ar")
        base = {"bitcoin": {"brl": 336000.0, "usd": 60500.0, "brl_24h_change": 0.5},
                "ethereum": {"brl": 9400.0, "usd": 1700.0, "brl_24h_change": 1.0}}
        base.update(precos_override or {})
        return reg(registro, "precos", {k: v for k, v in base.items() if k in ids})

    def mercados(registro, n, **_):
        return reg(registro, "mercados",
                   coingecko.interpretar_mercados(fixture_json("coingecko_markets.json")))

    def candles_b(registro, par, **_):
        if "binance" in falhar or par != "BTCUSDT":
            raise ErroFonte("sem par")
        c = binance.interpretar_candles(fixture_json("binance_btc.json"))
        # reposiciona as datas para terminar "hoje" em relação a AGORA
        desloc = AGORA - c[-1].abertura_em - timedelta(hours=6)
        c = [type(x)(x.abertura_em + desloc, x.abertura, x.maxima, x.minima, x.fechamento,
                     x.volume) for x in c]
        return reg(registro, "binance", c)

    def candles_k(registro, par, **_):
        raise ErroFonte("kraken fora")

    def fng(registro, **_):
        return reg(registro, "fng", sentimento.interpretar(fixture_json("fng.json")))

    return Fontes(precos=precos, mercados=mercados, candles_binance=candles_b,
                  candles_kraken=candles_k, fear_greed=fng)


def carteira_com_btc(stop):
    c = Carteira(modo="simulacao", moeda="BRL", capital_inicial=50.0, caixa=35.0,
                 pico_patrimonio=50.0)
    from comite.carteira import Posicao
    c.posicoes.append(Posicao(id="abc", simbolo="BTC", coingecko_id="bitcoin",
                              quantidade=15 / 340000, preco_entrada_brl=340000.0,
                              valor_investido_brl=15.0, stop_brl=stop,
                              alvos_brl=[380000.0], aberta_em="2026-11-30T00:00:00+00:00",
                              evidencia_preco="EV-0"))
    return c


def test_checagem_completa_sem_falhas_no_btc(fixture_json, config):
    reg = RegistroEvidencias()
    rel = executar_checagem(config, carteira_com_btc(300000.0), reg,
                            fontes_falsas(fixture_json), agora=AGORA)
    btc = rel.nucleo[0]
    assert btc.tecnico is not None and btc.fonte_tecnico == "binance"
    assert rel.patrimonio_brl is not None
    assert rel.sentimento["valor"] == 12
    assert any(a.tipo == "medo_extremo" for a in rel.alertas)
    # ETH não tem candles nas fontes falsas -> falha registrada, nada inventado
    eth = rel.nucleo[1]
    assert eth.tecnico is None
    assert any("ETH" in f for f in rel.falhas)
    assert any(a.tipo == "dados_indisponiveis" for a in rel.alertas)
    # candle em andamento descartado: último candle usado já fechou
    assert btc.tecnico["candles"] == 249


def test_stop_atingido_aciona_comite(fixture_json, config):
    rel = executar_checagem(config, carteira_com_btc(337000.0), RegistroEvidencias(),
                            fontes_falsas(fixture_json), agora=AGORA, incluir_radar=False)
    assert any(a.tipo == "stop_atingido" and a.nivel == "ALTA" for a in rel.alertas)
    assert rel.acionar_comite


def test_sem_precos_nao_avalia_carteira(fixture_json, config):
    rel = executar_checagem(config, carteira_com_btc(300000.0), RegistroEvidencias(),
                            fontes_falsas(fixture_json, falhar=("precos",)), agora=AGORA,
                            incluir_radar=False)
    assert rel.patrimonio_brl is None and not rel.posicoes
    assert any("carteira não avaliada" in f for f in rel.falhas)


def test_divergencia_entre_fontes(fixture_json, config):
    rel = executar_checagem(config, carteira_com_btc(300000.0), RegistroEvidencias(),
                            fontes_falsas(fixture_json, precos_override={
                                "bitcoin": {"brl": 336000.0, "usd": 70000.0,
                                            "brl_24h_change": 0.5}}),
                            agora=AGORA, incluir_radar=False)
    assert any(a.tipo == "divergencia_fontes" for a in rel.alertas)


def test_relatorios_formatam(fixture_json, config):
    from comite.config import fuso
    reg = RegistroEvidencias()
    rel = executar_checagem(config, carteira_com_btc(300000.0), reg,
                            fontes_falsas(fixture_json), agora=AGORA)
    curto = mensagem_curta(rel, fuso(config))
    md = markdown_completo(rel, reg, fuso(config))
    assert "09:00" in curto and len(curto) < 4000
    assert "## Fontes (registro de evidências)" in md and "EV-000001" in md
    assert "sem garantia de retorno" in curto
