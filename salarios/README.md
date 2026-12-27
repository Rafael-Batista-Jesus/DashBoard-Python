# Salários na área de dados

[Todos os dashboards](../README.md) · [Histórico da pasta](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commits/nova-versao/salarios/)

O iniciador aplica o tema escuro somente ao painel de salários. Os mapas usam uma escala de roxo profundo a lilás claro, em ordem crescente de valor.

Na raiz, abra **Iniciar-Salarios.cmd** com dois cliques e acesse [o painel de salários](http://127.0.0.1:8502/). Mantenha o terminal aberto durante o uso e pressione **Ctrl+C** para encerrar.

O [painel](painel_salarios.py) usa a [base tratada da aula 4](https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/ed31ff6537ad0e1711466576e5e95a908c43d9c8/dados-imersao-final.csv) indicada no [notebook original](../aulas.ipynb). Na primeira execução, baixa e verifica o CSV. Depois reutiliza a cópia local em `dados/salarios-aula.csv`, que fica fora do Git.

Os 133.339 registros cobrem 2020 a 2025. Os gráficos usam a coluna `usd`, que expressa o salário anual em dólares. Deixe um filtro vazio para incluir todas as opções. Experimente selecionar **Brasil (BR)** em **País de residência** e comparar a média com a mediana. A amostra é concentrada nos EUA e os resultados descrevem apenas os registros observados.

Em **Visão geral**, o mapa de bolhas agrupa os registros por país de residência. O tamanho representa a quantidade de registros, com um tamanho mínimo para manter grupos pequenos visíveis. A cor representa o salário mediano anual. Use **Salário anual (US$)** para filtrar todo o painel por faixa salarial.

Em **Mapa salarial**, alterne entre mediana, média e número de registros por país de residência. Os contornos do mapa são carregados pela internet pelo Plotly. A tabela inclui também os registros de Kosovo, sem código ISO de três letras na base.

Em **Distribuição**, compare o histograma dos salários, os cargos mais frequentes e os modelos de trabalho. Em **Dados e exportação**, baixe o recorte completo em CSV. O painel calcula apenas os gráficos da aba aberta. Os filtros laterais valem para todas as abas.

## Histórico de atualizações

| Commit | Atualização |
|---|---|
| [`0eec0cf`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/0eec0cfcabf2540149e7b12b223e0dc9b0cdfead) | Cartões translúcidos e fundos transparentes nos gráficos e mapas. |
| [`994d99b`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/994d99bf194887e0621320764bd19387cc8bdc87) | Carregamento por aba, filtros combinados e histograma calculado em Python. |
| [`ea32c8a`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/ea32c8a78962dbf75b1fd9663787ef597957ae54) | Tema escuro com escala de roxo e lilás. |
| [`46ad811`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/46ad811a6c1429484f334366570857b482d119e0) | Mapa de bolhas, ranking de países e filtro por faixa salarial. |
| [`165fd6d`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/165fd6d888748812e62eb877d1cf99d478a1828d) | Mapa por país com opções de média, mediana e quantidade de registros. |
| [`101a00e`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/101a00e148ddb2b7c5fc21b20887659f6a016456) | Primeiro painel com salários de 2020 a 2025 e exportação CSV. |
| [`5bc946c`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/5bc946cd87269fa4abe72fcdf6b5c3f9dfdb2ea8) | Notebook da aula que deu origem à análise. |
