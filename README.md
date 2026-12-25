# pyFormDin 

Projeto em Python 🐍 para recriar as ideas do [FormDin do PHP](https://github.com/bjverde/formDin5)

## Instalação manual
1. Crie uma pasta no seu projeto com o nome pyformdin

## Dependências

Python 3.10 ou superior, `rich` e `babel`:

```shell
python -m pip install rich babel
```

## Como usar

Para ver tudo funcionando, rode na pasta acima da pasta do pyFormDin, com o nome que ela tiver:

```shell
python -m pyFormDin.exemplo
```

No seu programa:

```python
from pyFormDin.console_formatter import ConsoleFormatter

cf = ConsoleFormatter()
cf.print_title("Meu Programa", "vendas do dia", versao="1.0")

# Tabela: colunas de números ficam à direita, no formato brasileiro
cf.print_table(["Produto", "Preço", "Variação"], [
    ["Café", 18.9, cf.signed(4.2, sufixo="%")],   # verde
    ["Pão", 7.5, cf.signed(-1.5, sufixo="%")],    # vermelho
])

# Quadros: um só, ou vários lado a lado
cf.print_panel("Pedido", {"Cliente": "Ana", "Total": 59.9})
cf.print_panels(
    ("Compra", {"Total": 10.0}),
    ("Venda", {"Total": 12.0}, "green"),
)

# Espera: some quando o bloco termina
with cf.loading("Consultando..."):
    consulta_demorada()

# Menu: devolve a posição escolhida, a partir de 0, ou None se a pessoa sair
escolha = cf.menu("O que fazer?", ["Consultar", ("Sair", "fecha o programa")])
```

| Método | Para que serve |
| :--- | :--- |
| `print_title` | Cabeçalho de uma linha |
| `print_banner` | Cabeçalho completo; passe `nome` com o nome do seu programa |
| `print_table` | Tabela alinhada |
| `print_panel` e `print_panels` | Quadros com campos e valores |
| `signed` | Número verde ou vermelho, conforme o sinal |
| `loading` | Aviso de espera com o tempo decorrido |
| `menu` | Menu com as setas do teclado; sem terminal, pede o número |
| `print_ok`, `print_info`, `print_warning`, `print_error` | Mensagens |

## Testes

```shell
python -m pip install pytest pywinpty   # pywinpty só no Windows
python -m pytest -q tests
```
