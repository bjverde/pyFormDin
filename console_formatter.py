import os
import re

from rich import box
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from .console_menu import ConsoleMenu
from .console_pagina import Paginador
from .number_helper import NumberHelper

# Texto que é só um número formatado, com sinal, moeda ou % opcionais: "-1.234,56", "R$ 10,00", "0,38%"
NUMERO = re.compile(r"^(US\$|R\$|\$)?\s*[+-]?\s*[\d.,]*\d\s*%?$")
# Largura mínima do terminal para mostrar quadros lado a lado
LARGURA_LADO_A_LADO = 80

class ConsoleFormatter:
    def __init__(self):
        self.console = Console()
        self.orange_btc = "\033[38;2;255;165;0m"
        self.number_helper = NumberHelper()

    def clear(self):
        import os
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")

    def print_banner(self, versao, description, autor, link, nome):
        """
        Exibe o cabeçalho completo do programa.

        Args:
            nome (str): Nome do programa, obrigatório.
        """
        content = Text()
        content.append(f"{nome} v{versao}\n", style="bold cyan")
        content.append(f"{description}\n", style="yellow")
        content.append(f"Autor: {autor}\n", style="green")
        content.append(f"Link: {link}", style="green")

        panel = Panel(
            Align.center(content),
            title=Text(nome, style="bold magenta"),
            border_style="bright_blue",
            padding=(1, 2)
        )
        self.console.print(panel)
        print()

    def print_rule(self, msg=None, style=None, align="left", characters="_"):
        """
        Exibe uma linha horizontal (Rule) no console, opcionalmente com texto centralizado e estilo personalizado.

        Args:
            msg (str, optional): Texto a ser exibido na linha. Se None, apenas a linha é mostrada.
            style (str, optional): Estilo/cor da linha e do texto (ex: "bold green").
            align (str, optional): Alinhamento do texto na linha ("left", "center", "right"). Default: "left".
            characters (str, optional): Caractere(s) usados para desenhar a linha. Default: "_".
        """
        rule = Rule(msg, style=style, align=align, characters=characters)
        self.console.print(rule)

    def print_msg(self, msg, styleText, icon, showIcon=True):
        """
        Exibe uma mensagem formatada no console, com ícone, cor e alinhamento à esquerda.

        Args:
            msg (str or list/tuple): Mensagem a ser exibida. Pode ser uma string ou uma lista/tupla de strings (cada linha será impressa separadamente).
            styleText (str): Estilo/cor do texto (ex: "bold green", "bold red").
            icon (str): Ícone Unicode a ser exibido antes da mensagem (ex: "✅", "❌").
            showIcon (bool, optional): Se True, exibe o ícone; se False, omite. Default: True.

        Exibe uma linha horizontal antes da mensagem usando Rule.
        """
        icon = icon if showIcon else ""
        self.console.print(Rule())  # Linha simples
        if isinstance(msg, (list, tuple)):
            for linha in msg:
                content = Text(f"{icon}  {linha}", style=styleText, justify="left")
                self.console.print(content)
        else:
            content = Text(f"{icon}  {msg}", style=styleText, justify="left")
            self.console.print(content)
        self.console.print()

    def print_ok(self, msg, showIcon=True):
        self.print_msg(msg, "bold green", "✅", showIcon)

    def print_info(self, msg, showIcon=True):
        self.print_msg(msg, "bold blue", "ℹ️", showIcon)

    def print_warning(self, msg, showIcon=True):
        self.print_msg(msg, "bold yellow", "⚠️", showIcon)

    def print_error(self, msg, showIcon=True):
        self.print_msg(msg, "bold red", "❌", showIcon)

    def print_title(self, nome, detalhe="", versao=None):
        """
        Exibe um cabeçalho de uma linha.

        Exemplo: print_title("Meu Programa", "relatório de vendas", versao="1.0")
        """
        linha = Text(str(nome), style="bold cyan")
        if versao:
            linha.append(f" v{versao}", style="not bold default dim")
        if detalhe:
            linha.append(f"  {detalhe}", style="not bold default")
        self.console.print(linha)
        self.console.print()

    def signed(self, valor, casas=2, sufixo=""):
        """
        Formata um número com sinal: verde se positivo, vermelho se negativo.
        O retorno pode ir em print_table, print_panel ou console.print.

        Exemplo: signed(-1234.5) mostra -1.234,50 em vermelho
        """
        texto = self.number_helper.format_number_default(valor, casas=casas)
        if not any(c in "123456789" for c in texto):
            return Text(texto.lstrip("-") + sufixo)  # zero, ou que arredonda para zero
        if valor > 0:
            return Text(f"+{texto}{sufixo}", style="bold green")
        return Text(f"{texto}{sufixo}", style="bold red")

    def estilizado(self, texto, estilo):
        """
        Devolve um texto com estilo do rich (por exemplo "bold green"), pronto para tabelas e quadros.
        Assim quem usa o pyFormDin não precisa importar o rich.

        Exemplo: estilizado("sem dívida", "bold red")
        """
        return Text(str(texto), style=estilo or "")

    def _celula(self, valor):
        """Converte um valor em texto. Números seguem o formato brasileiro: 1234.5 vira 1.234,50."""
        if isinstance(valor, Text):
            return valor
        if valor is None:
            return Text("-")
        if isinstance(valor, bool):
            return Text("sim" if valor else "não")
        if isinstance(valor, int):
            return Text(self.number_helper.format_number_default(valor, casas=0))
        if isinstance(valor, float):
            return Text(self.number_helper.format_number_default(valor))
        return Text(str(valor))

    def print_table(self, colunas, linhas, titulo=None):
        """
        Exibe uma tabela. Colunas só com números ficam alinhadas à direita.

        Args:
            colunas (list): Nomes das colunas.
            linhas (list): Lista de linhas; cada linha é uma lista com um valor por coluna.
            titulo (str, optional): Título acima da tabela.

        Exemplo: print_table(["Produto", "Preço"], [["Café", 18.9], ["Pão", 7.5]])
        """
        celulas = []
        for linha in linhas:
            linha = [self._celula(valor) for valor in linha]
            if len(linha) != len(colunas):
                raise ValueError(f"A linha tem {len(linha)} valores, mas a tabela tem {len(colunas)} colunas.")
            celulas.append(linha)

        tabela = Table(title=Text(titulo, style="bold") if titulo else None, title_justify="left",
                       box=box.SIMPLE_HEAD, header_style="bold cyan")
        for i, nome in enumerate(colunas):
            valores = [linha[i].plain for linha in celulas if linha[i].plain not in ("", "-")]
            numerica = bool(valores) and all(NUMERO.match(valor) for valor in valores)
            tabela.add_column(Text(str(nome)), justify="right" if numerica else "left")
        for linha in celulas:
            tabela.add_row(*linha)
        self.console.print(tabela)

    def _quadro(self, titulo, dados, style):
        grade = Table.grid(padding=(0, 2), expand=True)
        grade.add_column(style="dim")
        grade.add_column(justify="right")
        for campo, valor in dados.items():
            grade.add_row(Text(str(campo)), self._celula(valor))
        return Panel(grade, title=Text(str(titulo)), title_align="left", border_style=style, padding=(0, 1))

    def print_panel(self, titulo, dados, style="bright_blue"):
        """
        Exibe um quadro com campos e valores.

        Args:
            titulo (str): Título do quadro.
            dados (dict): Campos e valores, na ordem em que aparecem.
            style (str, optional): Cor da borda.

        Exemplo: print_panel("Pedido", {"Cliente": "Ana", "Total": 59.9})
        """
        self.console.print(self._quadro(titulo, dados, style))

    def print_panels(self, *quadros):
        """
        Exibe quadros lado a lado ou, em terminal estreito, um embaixo do outro.

        Args:
            quadros: Um (titulo, dados) ou (titulo, dados, style) para cada quadro.

        Exemplo: print_panels(("Compra", {"Total": 10.0}), ("Venda", {"Total": 12.0}, "green"))
        """
        paineis = [self._quadro(q[0], q[1], q[2] if len(q) > 2 else "bright_blue") for q in quadros]
        if self.console.width < LARGURA_LADO_A_LADO:
            for painel in paineis:
                self.console.print(painel)
            return
        grade = Table.grid(expand=True, padding=(0, 1))
        for _ in paineis:
            grade.add_column(ratio=1)
        grade.add_row(*paineis)
        self.console.print(grade)

    def loading(self, msg):
        """
        Mostra uma animação com o tempo decorrido enquanto o bloco roda e a apaga no final.
        Se a saída não for um terminal, não mostra nada.

        Exemplo:
            with console_formatter.loading("Consultando..."):
                consulta_demorada()
        """
        progresso = Progress(SpinnerColumn(), TextColumn("{task.description}", markup=False), TimeElapsedColumn(),
                             console=self.console, transient=True, disable=not self.console.is_terminal)
        progresso.add_task(msg, total=None)
        return progresso

    def paginar(self, linhas, titulo=None):
        """
        Mostra um texto longo página a página, sem rolar o terminal.
        No terminal: setas movem uma linha, Espaço/PgDn avançam uma página, PgUp/b voltam, q sai.
        Fora do terminal (ex.: saída para arquivo), imprime todas as linhas de uma vez.

        Args:
            linhas (list of str): Linhas do texto.
            titulo (str, optional): Texto em negrito acima da página.

        Exemplo:
            cf.paginar(["linha 1", "linha 2"], titulo="Tags")
        """
        Paginador(self.console).mostrar(linhas, titulo)

    def menu(self, pergunta, opcoes, esc="sair"):
        """
        Mostra um menu e devolve a posição da opção escolhida, a partir de 0, ou None se a pessoa sair.
        Escolha com as setas ou com o número; Enter confirma e Esc sai (ou volta, se esc="voltar").

        Args:
            pergunta (str): Texto acima das opções.
            opcoes (list): Textos ou pares (texto, descrição).
            esc (str, optional): Texto da tecla Esc na legenda. Use "voltar" em submenus. Default: "sair".

        Exemplo: menu("O que fazer?", ["Consultar", ("Sair", "fecha o programa")])
        """
        return ConsoleMenu(self.console).escolher(pergunta, opcoes, esc)
