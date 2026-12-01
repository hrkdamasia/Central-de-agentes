import pytest

from comite.carteira import Carteira, RegraViolada

PERFIL = {"risco_maximo_por_operacao_pct": 3.0, "posicoes_abertas_max": 2,
          "caixa_minimo_pct": 20.0, "freio_perda_pct": 10.0,
          "taxa_estimada_por_lado_pct": 0.5}


def nova():
    return Carteira(modo="simulacao", moeda="BRL", capital_inicial=50.0, caixa=50.0,
                    pico_patrimonio=50.0)


def comprar(c, **kw):
    base = dict(simbolo="BTC", coingecko_id="bitcoin", valor_brl=15.0, preco_brl=100.0,
                stop_brl=94.0, alvos_brl=[110.0], perfil=PERFIL, evidencia_preco="EV-1",
                precos_brl={"bitcoin": 100.0, "ethereum": 10.0})
    base.update(kw)
    return c.comprar(**base)


def test_compra_valida_desconta_taxa():
    c = nova()
    p = comprar(c)
    assert c.caixa == pytest.approx(35.0)
    assert p.quantidade == pytest.approx(15 * 0.995 / 100)


def test_recusa_risco_acima_do_limite():
    with pytest.raises(RegraViolada, match="perda no stop"):
        comprar(nova(), stop_brl=80.0)


def test_recusa_stop_acima_da_entrada_e_alvo_abaixo():
    with pytest.raises(RegraViolada, match="stop"):
        comprar(nova(), stop_brl=101.0)
    with pytest.raises(RegraViolada, match="alvo"):
        comprar(nova(), alvos_brl=[99.0])


def test_recusa_alvo_que_nao_cobre_taxas():
    with pytest.raises(RegraViolada, match="taxas"):
        comprar(nova(), alvos_brl=[100.5])


def test_recusa_caixa_minimo_e_limite_de_posicoes():
    c = nova()
    with pytest.raises(RegraViolada, match="caixa"):
        comprar(c, valor_brl=45.0, stop_brl=98.0)
    comprar(c)
    comprar(c, simbolo="ETH", coingecko_id="ethereum", preco_brl=10.0, stop_brl=9.4,
            alvos_brl=[11.0])
    with pytest.raises(RegraViolada, match="posições"):
        comprar(c, valor_brl=5.0)


def test_freio_de_perda():
    c = nova()
    c.pico_patrimonio = 60.0  # patrimônio 50 = 16,7% abaixo do pico
    with pytest.raises(RegraViolada, match="freio"):
        comprar(c)


def test_venda_parcial_e_total(tmp_path):
    c = nova()
    p = comprar(c)
    qtd_inicial = p.quantidade
    recebido = c.vender(posicao_id=p.id, preco_brl=110.0, perfil=PERFIL,
                        evidencia_preco="EV-2", fracao=0.5)
    assert recebido == pytest.approx(qtd_inicial / 2 * 110 * 0.995)
    assert len(c.posicoes) == 1 and c.posicoes[0].valor_investido_brl == pytest.approx(7.5)
    c.vender(posicao_id=p.id, preco_brl=110.0, perfil=PERFIL, evidencia_preco="EV-3")
    assert not c.posicoes and c.caixa > 50.0
    caminho = tmp_path / "c.json"
    c.salvar(caminho)
    assert Carteira.carregar(caminho).caixa == pytest.approx(c.caixa)
