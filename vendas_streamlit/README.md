# Vendas em Streamlit

[Todos os dashboards](../README.md) · [Histórico da pasta](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commits/nova-versao/vendas_streamlit/)

## Comece pelo notebook

Em [projeto_vendas.ipynb](projeto_vendas.ipynb), investigue se a categoria com mais pedidos também é a que mais fatura. Abra o arquivo no VS Code, selecione **Dash_ (Python 3.13)** e pressione **Shift + Enter** para avançar de célula em célula. As saídas da primeira execução já estão salvas.

1. Explore as 180 linhas de [dados/exemplo.csv](../dados/exemplo.csv) com Pandas.
2. Confira os campos vazios e as duplicatas. Calcule o ticket médio a partir dos totais.
3. Compare receita e pedidos com Plotly. Experimente trocar `medida` para `"pedidos"`.
4. Confira os resultados no painel interativo.

## Painel da aula em Streamlit

Na raiz, abra **Iniciar-Vendas.cmd** com dois cliques. O painel roda em [127.0.0.1:8501](http://127.0.0.1:8501/). Mantenha a janela do terminal aberta durante o uso e pressione **Ctrl+C** para encerrar.

Para praticar, selecione **Site** de **Out** a **Dez**. Você deve encontrar 2.269 pedidos e R$ 419.244,00 em receita. Alterne entre receita e pedidos para comparar as categorias. **Baixar CSV** exporta as linhas filtradas. **Restaurar filtros** volta ao ano completo.

O código da interface está em [painel_vendas.py](painel_vendas.py). A função `preparar` em [vendas.py](vendas.py) verifica a base antes de calcular os totais. O notebook e o painel leem o mesmo CSV e podem ser executados de forma independente. Para trocar a base de ambos, altere `ARQUIVO` em `vendas.py`. As conclusões escritas no notebook se referem aos dados fictícios de 2025.

## Histórico de atualizações

| Commit | Atualização |
|---|---|
| [`0eec0cf`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/0eec0cfcabf2540149e7b12b223e0dc9b0cdfead) | Tema claro com efeito de vidro e gráficos transparentes. |
| [`994d99b`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/994d99bf194887e0621320764bd19387cc8bdc87) | Cache do CSV, destaque do mês de pico e gráficos mais leves. |
| [`2e18b72`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/2e18b72b218e8c9ee99039fad896f795cd3a5b9e) | Notebook, validação da base, filtros por período, canal e categoria, gráficos e exportação. |
