# Dashboards de salários e vendas

Cada pasta reúne o código do painel, as instruções de uso e o histórico de atualizações. Os links dos históricos incluem os commits anteriores à separação das pastas.

| Dashboard | Iniciador na raiz | Endereço local | Histórico |
|---|---|---|---|
| [Salários · Streamlit](salarios/) | `Iniciar-Salarios.cmd` | [8502](http://127.0.0.1:8502/) | [Salários](salarios/README.md#histórico-de-atualizações) |
| [Vendas · Streamlit](vendas_streamlit/) | `Iniciar-Vendas.cmd` | [8501](http://127.0.0.1:8501/) | [Vendas em Streamlit](vendas_streamlit/README.md#histórico-de-atualizações) |
| [Vendas · Dash](vendas_dash/) | `Iniciar.cmd` | [8050](http://127.0.0.1:8050/) | [Vendas em Dash](vendas_dash/README.md#histórico-de-atualizações) |

## Como começar

Depois de preparar o ambiente Python, abra o iniciador escolhido com dois cliques. Mantenha o terminal aberto durante o uso. Pressione **Ctrl+C** no terminal para encerrar o painel correspondente.

Para acompanhar as análises passo a passo, abra o [notebook da aula de salários](aulas.ipynb) ou o [projeto de vendas](vendas_streamlit/projeto_vendas.ipynb). Selecione o kernel **Dash_ (Python 3.13)** no VS Code.

## Arquivos compartilhados

- Os dois painéis de vendas usam [dados fictícios de 2025](dados/exemplo.csv).
- O painel de salários baixa a base da aula na primeira execução. O arquivo local fica fora do Git.
- Os painéis em Streamlit usam o [estilo de vidro](estilos/glass.css) e a [configuração local](.streamlit/config.toml). O iniciador de salários aplica o tema escuro.
- As dependências estão em [requirements.txt](requirements.txt).

## Ambiente Python

O ambiente isolado fica em `%USERPROFILE%\.virtualenvs\Dash_`, fora do OneDrive. As versões estão registradas em `requirements.txt`. Para conferir a instalação no PowerShell, execute na pasta do projeto

```powershell
& "$HOME\.virtualenvs\Dash_\Scripts\python.exe" -m pip check
```

Para recriar o ambiente em outro computador com Windows e Python 3.13, abra o PowerShell na pasta do projeto e execute

```powershell
py -3.13 -m venv "$HOME\.virtualenvs\Dash_"
$python = "$HOME\.virtualenvs\Dash_\Scripts\python.exe"
& $python -m pip install -r requirements.txt
& $python -m ipykernel install --user --name dash-local-313 --display-name "Dash_ (Python 3.13)"
.\Iniciar-Vendas.cmd
```
