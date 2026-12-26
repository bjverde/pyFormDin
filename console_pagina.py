import sys

from rich.live import Live
from rich.text import Text

from .console_menu import BAIXO, CIMA, ESC, PGDN, PGUP, ler_tecla

# Linhas que não são texto da página: rodapé e margem do terminal
RESERVA = 4


def janela(linhas, inicio, altura):
    """Devolve as linhas visíveis a partir de `inicio`, sem passar do fim do texto."""
    inicio = max(0, min(inicio, max(0, len(linhas) - altura)))
    return inicio, linhas[inicio:inicio + altura]


class Paginador:
    """Mostra um texto longo página a página. Use pelo método paginar do ConsoleFormatter."""

    def __init__(self, console):
        self.console = console

    def mostrar(self, linhas, titulo=None):
        linhas = [str(linha) for linha in linhas]
        if not (self.console.is_terminal and sys.stdin.isatty()):
            for linha in linhas:
                self.console.print(Text(linha, justify="left"))
            return
        altura = max(3, self.console.size.height - RESERVA)
        inicio = 0
        with Live(self._desenhar(linhas, inicio, altura, titulo), console=self.console,
                  auto_refresh=False, transient=True) as live:
            while True:
                tecla = ler_tecla()
                if tecla in (ESC, "q", "Q"):
                    break
                if tecla == CIMA:
                    inicio -= 1
                elif tecla == BAIXO:
                    inicio += 1
                elif tecla in (PGDN, " "):
                    inicio += altura
                elif tecla in (PGUP, "b", "B"):
                    inicio -= altura
                else:
                    continue
                inicio, _ = janela(linhas, inicio, altura)
                live.update(self._desenhar(linhas, inicio, altura, titulo), refresh=True)

    def _desenhar(self, linhas, inicio, altura, titulo):
        inicio, visiveis = janela(linhas, inicio, altura)
        tela = Text()
        if titulo:
            tela.append(f"{titulo}\n", style="bold")
        tela.append("\n".join(visiveis) + "\n", justify="left")
        fim = inicio + len(visiveis)
        tela.append(f"Linhas {inicio + 1 if visiveis else 0}-{fim} de {len(linhas)}   "
                    "setas: uma linha   Espaço/PgDn: próxima página   PgUp/b: página anterior   q: sair",
                    style="dim")
        return tela
