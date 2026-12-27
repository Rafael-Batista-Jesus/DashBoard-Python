# Dash_ · Salários e vendas

## Salários na área de dados

O iniciador aplica o tema escuro somente ao painel de salários. Os mapas usam uma escala de roxo profundo a lilás claro, em ordem crescente de valor.

Abra **Iniciar-Salarios.cmd** com dois cliques e acesse [o painel de salários](http://127.0.0.1:8502/). Mantenha o terminal aberto durante o uso e pressione **Ctrl+C** para encerrar.

O [painel](painel_salarios.py) usa a [base tratada da aula 4](https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/ed31ff6537ad0e1711466576e5e95a908c43d9c8/dados-imersao-final.csv) indicada no [notebook original](aulas.ipynb). Na primeira execução, baixa e verifica o CSV. Depois reutiliza a cópia local em `dados/salarios-aula.csv`, que fica fora do Git.

Os 133.339 registros cobrem 2020 a 2025. Os gráficos usam a coluna `usd`, que expressa o salário anual em dólares. Deixe um filtro vazio para incluir todas as opções. Experimente selecionar **Brasil (BR)** em **País de residência** e comparar a média com a mediana. A amostra é concentrada nos EUA e os resultados descrevem apenas os registros observados.

Em **Visão geral**, o mapa de bolhas agrupa os registros por país de residência. O tamanho representa a quantidade de registros, com um tamanho mínimo para manter grupos pequenos visíveis. A cor representa o salário mediano anual. Use **Salário anual (US$)** para filtrar todo o painel por faixa salarial.

Em **Mapa salarial**, alterne entre mediana, média e número de registros por país de residência. Os contornos do mapa são carregados pela internet pelo Plotly. A tabela inclui também os registros de Kosovo, sem código ISO de três letras na base.

Em **Distribuição**, compare o histograma dos salários, os cargos mais frequentes e os modelos de trabalho. Em **Dados e exportação**, baixe o recorte completo em CSV. O painel calcula apenas os gráficos da aba aberta. Os filtros laterais valem para todas as abas.

## Projeto de vendas

### Comece pelo notebook

Em [projeto_vendas.ipynb](projeto_vendas.ipynb), investigue se a categoria com mais pedidos também é a que mais fatura. Abra o arquivo no VS Code, selecione **Dash_ (Python 3.13)** e pressione **Shift + Enter** para avançar de célula em célula. As saídas da primeira execução já estão salvas.

1. Explore as 180 linhas de [dados/exemplo.csv](dados/exemplo.csv) com Pandas.
2. Confira os campos vazios e as duplicatas. Calcule o ticket médio a partir dos totais.
3. Compare receita e pedidos com Plotly. Experimente trocar `medida` para `"pedidos"`.
4. Confira os resultados no painel interativo.

## Painel da aula em Streamlit

Abra **Iniciar-Vendas.cmd** com dois cliques. O painel roda em [127.0.0.1:8501](http://127.0.0.1:8501/). Mantenha a janela do terminal aberta durante o uso e pressione **Ctrl+C** para encerrar.

Para praticar, selecione **Site** de **Out** a **Dez**. Você deve encontrar 2.269 pedidos e R$ 419.244,00 em receita. Alterne entre receita e pedidos para comparar as categorias. **Baixar CSV** exporta as linhas filtradas. **Restaurar filtros** volta ao ano completo.

O código da interface está em [painel_vendas.py](painel_vendas.py). A função `preparar` em [vendas.py](vendas.py) verifica a base antes de calcular os totais. O notebook e o painel leem o mesmo CSV e podem ser executados de forma independente. Para trocar a base de ambos, altere `ARQUIVO` em `vendas.py`. As conclusões escritas no notebook se referem aos dados fictícios de 2025.

## Painel original em Dash

Abra **Iniciar.cmd** com dois cliques. O navegador abre em [127.0.0.1:8050](http://127.0.0.1:8050/). Mantenha o terminal aberto durante o uso e pressione **Ctrl+C** nele para encerrar. O painel roda apenas neste computador.

No VS Code, abra a pasta **Dash_** e pressione **F5** para executar com o depurador. Se o editor já estava aberto durante a instalação, reinicie-o para carregar as extensões e abra um terminal novo. Para notebooks, escolha o kernel **Dash_ (Python 3.13)**.

### Personalização do Dash

- `app.py` lê os dados, calcula os indicadores e atualiza o gráfico conforme o canal selecionado.
- `assets/painel.css` define a aparência do painel.
- `dados/exemplo.csv` contém vendas fictícias de 2025. Cada linha representa um canal e uma categoria em um mês. Use meses de 1 a 12, pedidos inteiros e receita em reais, sem o símbolo da moeda.

Para usar dados reais, salve uma cópia com outro nome em `dados` e ajuste `ARQUIVO` em `app.py`. Mantenha as colunas `mes`, `canal`, `categoria`, `pedidos` e `receita`. Para planilhas XLSX, troque `pd.read_csv(ARQUIVO)` por `pd.read_excel(ARQUIVO)`. Atualize o período no título e no rodapé. Reinicie o painel após as alterações.

A pasta do projeto fica no OneDrive. O arquivo `.gitignore` exclui os demais arquivos de `dados` do Git, mas a sincronização do OneDrive continua valendo.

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
