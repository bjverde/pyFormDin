"""Roda o exemplo em um terminal de verdade e aperta as setas. No Windows, usa o pywinpty."""
import os
import subprocess
import sys
import threading
import time

import pytest

from conftest import RAIZ

COMANDO = [sys.executable, "-m", f"{RAIZ.name}.exemplo"]


class TerminalUnix:
    def __init__(self):
        import pty
        self.mestre, escravo = pty.openpty()
        self.processo = subprocess.Popen(COMANDO, cwd=RAIZ.parent, stdin=escravo, stdout=escravo, stderr=escravo,
                                         env={**os.environ, "TERM": "xterm-256color"})
        os.close(escravo)

    def ler(self):
        return os.read(self.mestre, 4096).decode("utf-8", "ignore")

    def escrever(self, texto):
        os.write(self.mestre, texto.encode())

    def fechar(self):
        self.processo.kill()
        self.processo.wait()


class TerminalWindows:
    def __init__(self):
        winpty = pytest.importorskip("winpty")
        self.processo = winpty.PtyProcess.spawn(COMANDO, cwd=str(RAIZ.parent), dimensions=(40, 100))

    def ler(self):
        return self.processo.read(4096)

    def escrever(self, texto):
        self.processo.write(texto)

    def fechar(self):
        self.processo.close(force=True)


def usar(teclas, esperado):
    terminal = TerminalWindows() if os.name == "nt" else TerminalUnix()
    tela = []

    def acompanhar():
        try:
            while True:
                tela.append(terminal.ler())
        except (OSError, EOFError):
            pass

    def esperar(texto):
        limite = time.monotonic() + 30
        while texto not in "".join(tela):
            assert time.monotonic() < limite, f"não apareceu {texto!r} em: {''.join(tela)!r}"
            time.sleep(0.05)

    threading.Thread(target=acompanhar, daemon=True).start()
    try:
        esperar("confirmar")
        for tecla in teclas:
            terminal.escrever(tecla)
            time.sleep(0.3)
        esperar(esperado)
    finally:
        terminal.fechar()


@pytest.mark.parametrize("teclas, esperado", [
    (["\r"], "Compras"),                       # Enter na primeira opção: tabela
    (["\x1b[B", "\r"], "Resultado"),           # seta para baixo: quadros
    (["\x1b[A", "\r"], "Deu erro."),           # seta para cima dá a volta: mensagens
])
def test_menu_com_setas_em_terminal_de_verdade(teclas, esperado):
    usar(teclas, esperado)
