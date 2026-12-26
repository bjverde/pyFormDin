import io
import os
import sys

import pytest
from rich.console import Console

from conftest import importar

formatter = importar("console_formatter")
menu = importar("console_menu")


def novo(largura=100, terminal=False):
    cf = formatter.ConsoleFormatter()
    cf.console = Console(file=io.StringIO(), width=largura, force_terminal=terminal, color_system=None)
    return cf


def saida(cf):
    return cf.console.file.getvalue()


def test_banner_usa_o_nome_informado():
    cf = novo()
    cf.print_banner("1.0", "Descrição", "Autor", "link", nome="Outro")
    assert "Outro v1.0" in saida(cf) and "pyDefi" not in saida(cf)


def test_banner_exige_nome():
    with pytest.raises(TypeError):
        novo().print_banner("1.0", "Descrição", "Autor", "link")


def test_estilizado_mantem_texto_e_estilo():
    r = novo().estilizado("sem dívida", "bold red")
    assert (r.plain, str(r.style)) == ("sem dívida", "bold red")


def test_mensagens_usam_o_console_da_instancia():
    cf = novo()
    cf.print_ok("Tudo certo")
    cf.print_warning(["linha 1", "linha 2"])
    cf.print_error("Falhou", showIcon=False)
    cf.print_info("Info")
    saida_texto = saida(cf)
    assert "Tudo certo" in saida_texto and "linha 2" in saida_texto
    assert "Falhou" in saida_texto and "Info" in saida_texto


def test_paginar_fora_do_terminal_imprime_tudo():
    cf = novo()
    cf.paginar([f"linha {i}" for i in range(30)], titulo="Tags")
    saida_texto = saida(cf)
    assert "linha 0" in saida_texto and "linha 29" in saida_texto


def test_tela_do_paginador_monta_sem_erro():
    pag = importar("console_pagina")
    cf = novo()
    tela = pag.Paginador(cf.console)._desenhar([f"linha {i}" for i in range(20)], 5, 4, "Tags")
    assert "linha 5" in tela.plain and "linha 8" in tela.plain and "Linhas 6-9 de 20" in tela.plain


def test_janela_nao_passa_do_fim_nem_do_inicio():
    pag = importar("console_pagina")
    linhas = list(range(10))
    assert pag.janela(linhas, -5, 4) == (0, [0, 1, 2, 3])
    assert pag.janela(linhas, 8, 4) == (6, [6, 7, 8, 9])
    assert pag.janela(linhas, 3, 4) == (3, [3, 4, 5, 6])


def test_legenda_do_menu_mostra_voltar_nos_submenus():
    cf = novo()
    tela = menu.ConsoleMenu(cf.console)._desenhar("Pergunta", [("Um", ""), ("Dois", "")], 0, "voltar")
    assert "Esc: voltar" in tela.plain
    assert "Esc: sair" in menu.ConsoleMenu(cf.console)._desenhar("Pergunta", [("Um", "")], 0).plain


def test_titulo_em_uma_linha():
    cf = novo()
    cf.print_title("Programa", "detalhe", versao="2.0")
    assert saida(cf).split("\n")[0].rstrip() == "Programa v2.0  detalhe"


@pytest.mark.parametrize("valor, casas, texto, estilo", [
    (1234.5, 2, "+1.234,50", "bold green"),
    (-38040, 0, "-38.040", "bold red"),
    (0, 2, "0,00", ""),
    (-0.001, 2, "0,00", ""),
])
def test_signed(valor, casas, texto, estilo):
    r = novo().signed(valor, casas=casas)
    assert (r.plain, str(r.style)) == (texto, estilo)


def test_tabela_alinha_numeros_a_direita_e_formata():
    cf = novo()
    cf.print_table(["Nome", "Valor"], [["Café", 1234.5], ["[Pão]", 7], ["Chá", None], ["Leite", cf.signed(-2.0)]])
    linhas = [linha.rstrip() for linha in saida(cf).splitlines()]
    fim = {len(linha) for linha in linhas if linha.endswith(("1.234,50", "  7", "-2,00", "Valor"))}
    assert len(fim) == 1
    assert "[Pão]" in saida(cf)  # colchetes são texto, não formatação


def test_tabela_com_data_fica_a_esquerda_e_linha_errada_avisa():
    cf = novo()
    cf.print_table(["Data de entrada"], [["24/12/2026"]])
    assert "  24/12/2026" in saida(cf) and "     24/12/2026" not in saida(cf)
    with pytest.raises(ValueError, match="2 colunas"):
        cf.print_table(["A", "B"], [["só um"]])


def test_quadros_lado_a_lado_ou_empilhados():
    quadros = (("Um", {"Total": 10.0}), ("Dois", {"Total": 20.0}, "green"))
    largo, estreito = novo(100), novo(60)
    largo.print_panels(*quadros)
    estreito.print_panels(*quadros)
    assert "Um" in saida(largo).splitlines()[0] and "Dois" in saida(largo).splitlines()[0]
    assert "Dois" not in saida(estreito).splitlines()[0] and "20,00" in saida(estreito)


def test_loading_nao_escreve_fora_do_terminal_e_repassa_erro():
    cf = novo()
    with pytest.raises(RuntimeError):
        with cf.loading("Consultando [1]..."):
            raise RuntimeError
    assert saida(cf).strip() == ""


class EntradaTerminal:
    def isatty(self):
        return True


@pytest.mark.parametrize("teclas, esperado", [
    ([menu.ENTER], 0),
    ([menu.BAIXO, menu.ENTER], 1),
    ([menu.CIMA, menu.ENTER], 2),
    (["3", "9", None, "x", menu.ENTER], 2),
    ([menu.BAIXO, menu.ESC], None),
])
def test_menu_com_setas(monkeypatch, teclas, esperado):
    fila = iter(teclas)
    monkeypatch.setattr(menu, "ler_tecla", lambda: next(fila))
    monkeypatch.setattr(sys, "stdin", EntradaTerminal())
    assert novo(terminal=True).menu("Qual?", ["A", ("B", "segunda"), "C"]) == esperado


@pytest.mark.parametrize("respostas, esperado", [(["7", "abc", "2"], 1), ([""], None)])
def test_menu_sem_terminal_pede_o_numero(monkeypatch, respostas, esperado):
    fila = iter(respostas)
    monkeypatch.setattr("builtins.input", lambda _: next(fila))
    assert novo().menu("Qual?", ["A", "B"]) == esperado


@pytest.mark.skipif(os.name != "nt", reason="só no Windows")
@pytest.mark.parametrize("codigos, esperado", [
    (["\xe0", "H"], menu.CIMA), (["\x00", "P"], menu.BAIXO), (["\r"], menu.ENTER), (["\x1b"], menu.ESC), (["2"], "2")])
def test_teclas_no_windows(monkeypatch, codigos, esperado):
    fila = iter(codigos)
    monkeypatch.setattr(menu.msvcrt, "getwch", lambda: next(fila))
    assert menu.ler_tecla() == esperado


@pytest.mark.skipif(os.name == "nt", reason="só no Linux e no macOS")
@pytest.mark.parametrize("codigos, esperado", [
    (b"\x1b[A", menu.CIMA), (b"\x1bOB", menu.BAIXO), (b"\n", menu.ENTER), (b"\x1b", menu.ESC), (b"2", "2")])
def test_teclas_no_unix(monkeypatch, codigos, esperado):
    import pty
    mestre, escravo = pty.openpty()
    with os.fdopen(escravo) as entrada:
        monkeypatch.setattr(sys, "stdin", entrada)
        # A tecla só chega depois que o terminal sai do modo de linha.
        original = menu.tty.setcbreak

        def setcbreak(fd):
            original(fd)
            os.write(mestre, codigos)

        monkeypatch.setattr(menu.tty, "setcbreak", setcbreak)
        assert menu.ler_tecla() == esperado
    os.close(mestre)
