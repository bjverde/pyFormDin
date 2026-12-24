"""
Mostra os recursos do pyFormDin no terminal.

Rode na pasta acima da pasta do pyFormDin, com o nome que ela tiver:
  python -m pyFormDin.exemplo
"""
import time

from .__about__ import __name__ as nome, __version__ as versao
from .console_formatter import ConsoleFormatter


def main():
    cf = ConsoleFormatter()
    cf.print_title(nome, "exemplos", versao=versao)

    escolha = cf.menu("O que você quer ver?", [
        ("Tabela", "números alinhados à direita"),
        ("Quadros", "lado a lado, com cores"),
        ("Espera", "animação de 3 segundos"),
        ("Mensagens", "ok, informação, aviso e erro"),
    ])
    if escolha == 0:
        cf.print_table(["Produto", "Quantidade", "Preço", "Variação"], [
            ["Café", 3, 18.9, cf.signed(4.2, sufixo="%")],
            ["Pão", 12, 7.5, cf.signed(-1.5, sufixo="%")],
        ], titulo="Compras")
    elif escolha == 1:
        cf.print_panels(
            ("Pedido", {"Cliente": "Ana", "Data": "24/12/2026", "Itens": 15}),
            ("Resultado", {"Receita": 1500.0, "Lucro": cf.signed(320.5)}, "green"),
        )
    elif escolha == 2:
        with cf.loading("Consultando..."):
            time.sleep(3)
        cf.print_ok("Consulta terminada.")
    elif escolha == 3:
        cf.print_ok("Deu certo.")
        cf.print_info("Informação.")
        cf.print_warning("Atenção.")
        cf.print_error("Deu erro.")


if __name__ == "__main__":
    main()
