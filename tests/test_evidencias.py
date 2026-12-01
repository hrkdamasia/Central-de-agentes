from datetime import datetime, timedelta, timezone

from comite.evidencias import RegistroEvidencias


def test_registrar_e_recuperar(tmp_path):
    reg = RegistroEvidencias(tmp_path / "ev.db")
    ev = reg.registrar(ferramenta="t.preco", fonte="Teste", endpoint="https://x",
                       parametros={"a": 1}, valor={"preco": 10.5}, resposta_bruta=b'{"p":10.5}')
    assert ev.id == "EV-000001"
    assert ev.hash_resposta.startswith("sha256:")
    lido = reg.obter("EV-000001")
    assert lido.valor == {"preco": 10.5}
    assert lido.parametros == {"a": 1}
    assert lido.coletado_em.tzinfo is not None
    assert reg.existe("EV-000001") and not reg.existe("EV-999999")


def test_ids_sequenciais_e_idade():
    reg = RegistroEvidencias()
    antigo = datetime.now(timezone.utc) - timedelta(minutes=90)
    a = reg.registrar(ferramenta="t", fonte="T", endpoint="e", parametros=None, valor=1,
                      resposta_bruta=b"1", coletado_em=antigo)
    b = reg.registrar(ferramenta="t", fonte="T", endpoint="e", parametros=None, valor=2,
                      resposta_bruta=b"2")
    assert (a.id, b.id) == ("EV-000001", "EV-000002")
    assert a.idade_minutos() >= 89
    assert [e.id for e in reg.listar()] == ["EV-000001", "EV-000002"]
