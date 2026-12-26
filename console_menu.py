import os
import sys

from rich.live import Live
from rich.text import Text

try:
    import msvcrt  # Windows
except ImportError:
    msvcrt = None
    import select
    import termios
    import tty

CIMA, BAIXO, ENTER, ESC = "cima", "baixo", "enter", "esc"
PGUP, PGDN = "pgup", "pgdn"


def _ler_tecla_windows():
    tecla = msvcrt.getwch()
    if tecla in ("\x00", "\xe0"):  # teclas especiais chegam em dois códigos
        return {"H": CIMA, "P": BAIXO, "I": PGUP, "Q": PGDN}.get(msvcrt.getwch())
    if tecla == "\x03":
        raise KeyboardInterrupt
    return {"\r": ENTER, "\x1b": ESC}.get(tecla, tecla)


def _ler_tecla_unix():
    fd = sys.stdin.fileno()
    antes = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        tecla = os.read(fd, 1)
        if tecla == b"":
            return ESC  # a entrada foi fechada
        if tecla == b"\x1b":
            # As setas chegam como Esc e mais dois códigos; Esc sozinho não tem continuação.
            if not select.select([fd], [], [], 0.05)[0]:
                return ESC
            return {b"[A": CIMA, b"OA": CIMA, b"[B": BAIXO, b"OB": BAIXO,
                    b"[5~": PGUP, b"[6~": PGDN}.get(os.read(fd, 3))
        return ENTER if tecla in (b"\r", b"\n") else tecla.decode("ascii", "ignore")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, antes)


ler_tecla = _ler_tecla_windows if msvcrt else _ler_tecla_unix


class ConsoleMenu:
    """Menu com as setas do teclado. Use pelo método menu do ConsoleFormatter."""

    def __init__(self, console):
        self.console = console

    def escolher(self, pergunta, opcoes, esc="sair"):
        opcoes = [(o, "") if isinstance(o, str) else tuple(o) for o in opcoes]
        if not opcoes:
            raise ValueError("O menu precisa de pelo menos uma opção.")
        if self.console.is_terminal and sys.stdin.isatty():
            return self._com_setas(pergunta, opcoes, esc)
        return self._com_numero(pergunta, opcoes)

    def _desenhar(self, pergunta, opcoes, atual, esc="sair"):
        largura = max(len(texto) for texto, _ in opcoes) + 3
        tela = Text(f"{pergunta}\n\n", style="bold")
        for i, (texto, descricao) in enumerate(opcoes):
            tela.append(f"  {'>' if i == atual else ' '} {i + 1}. {texto.ljust(largura)}",
                        style="cyan" if i == atual else "not bold default")
            tela.append(f"{descricao}\n", style="not bold default dim")
        tela.append(f"\n  Setas: escolher   Enter: confirmar   Esc: {esc}", style="not bold default dim")
        return tela

    def _com_setas(self, pergunta, opcoes, esc="sair"):
        atual = 0
        with Live(self._desenhar(pergunta, opcoes, atual, esc), console=self.console, auto_refresh=False,
                  transient=True) as live:
            while True:
                tecla = ler_tecla()
                if tecla == ENTER:
                    break
                if tecla == ESC:
                    return None
                if tecla == CIMA:
                    atual = (atual - 1) % len(opcoes)
                elif tecla == BAIXO:
                    atual = (atual + 1) % len(opcoes)
                elif tecla and tecla in "123456789" and int(tecla) <= len(opcoes):
                    atual = int(tecla) - 1
                live.update(self._desenhar(pergunta, opcoes, atual, esc), refresh=True)
        # O menu some da tela; fica só a escolha.
        self.console.print(Text.assemble((f"{pergunta} ", "bold"), (opcoes[atual][0], "cyan")))
        return atual

    def _com_numero(self, pergunta, opcoes):
        self.console.print(Text(pergunta, style="bold"))
        for i, (texto, descricao) in enumerate(opcoes, start=1):
            self.console.print(Text(f"  {i}. {texto}" + (f" - {descricao}" if descricao else "")))
        while True:
            try:
                resposta = input("Número da opção (vazio para sair): ").strip()
            except EOFError:
                return None
            if not resposta:
                return None
            if resposta.isdecimal() and 1 <= int(resposta) <= len(opcoes):
                return int(resposta) - 1
            self.console.print(Text(f"Escolha um número de 1 a {len(opcoes)}.", style="yellow"))
