# Vendas em Dash

[Todos os dashboards](../README.md) · [Histórico da pasta](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commits/nova-versao/vendas_dash/)

Na raiz, abra **Iniciar.cmd** com dois cliques. O navegador abre em [127.0.0.1:8050](http://127.0.0.1:8050/). Mantenha o terminal aberto durante o uso e pressione **Ctrl+C** nele para encerrar. O painel roda apenas neste computador.

No VS Code, abra a pasta **Dash_** e pressione **F5** para executar com o depurador. Se o editor já estava aberto durante a instalação, reinicie-o para carregar as extensões e abra um terminal novo. Para notebooks, escolha o kernel **Dash_ (Python 3.13)**.

## Personalização do Dash

- [app.py](app.py) lê os dados, calcula os indicadores e atualiza o gráfico conforme o canal selecionado.
- [assets/painel.css](assets/painel.css) define a aparência do painel.
- [dados/exemplo.csv](../dados/exemplo.csv) contém vendas fictícias de 2025. Cada linha representa um canal e uma categoria em um mês. Use meses de 1 a 12, pedidos inteiros e receita em reais, sem o símbolo da moeda.

Para usar dados reais, salve uma cópia com outro nome em `dados` e ajuste `ARQUIVO` em `app.py`. Mantenha as colunas `mes`, `canal`, `categoria`, `pedidos` e `receita`. Para planilhas XLSX, troque `pd.read_csv(ARQUIVO)` por `pd.read_excel(ARQUIVO)`. Atualize o período no título e no rodapé. Reinicie o painel após as alterações.

A pasta do projeto fica no OneDrive. O arquivo `.gitignore` exclui os demais arquivos de `dados` do Git, mas a sincronização do OneDrive continua valendo.

## Histórico de atualizações

| Commit | Atualização |
|---|---|
| [`2e18b72`](https://github.com/Rafael-Batista-Jesus/DashBoard-Python/commit/2e18b72b218e8c9ee99039fad896f795cd3a5b9e) | Painel original com filtro por canal, receita mensal, ranking de categorias e indicadores. |
