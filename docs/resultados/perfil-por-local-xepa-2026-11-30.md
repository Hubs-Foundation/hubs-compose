# Perfil por local da Cidade Xepa

30/11/2026 · Sala [Xepa World, jppNfDz](https://hubs.local:4000/jppNfDz/xepa-world) · [Admin → Desempenho](https://hubs.local:4000/admin#/performance?room=jppNfDz)

**Estado da coleta.** A sessão administradora na aba do Codex abriu o experimento 5. A primeira amostra foi salva e reaberta no Admin. A referência registrada do asset é a cena K6FXxSu, GLB 9ac8a881-2bb8-4480-a0c8-491e7d2d59b9. Esta rodada não confirmou a revisão servida.

## Protocolo

- Medir na mesma sessão desktop, com a aba em primeiro plano, perfil gráfico e resolução fixos. Anotar build, GPU, navegador, buffer, modo de render, taxa da tela, ocupação e cache. Observar 16,67 ms como orçamento a 60 Hz e 11,11 ms a 90 Hz.
- Separar entrada fria, travessia e regime estável. Usar janelas de até 60 s por captura. Registrar início, fim, local e sentido do movimento para identificar a captura no histórico.
- Usar a avenida como referência externa. Na Xepa Gallery, cobrir entrada e corredor, Cechk, Illustrash, Mädchen Vivi e Raaf em trechos próprios. Cobrir Objectos do Olhar e demais espaços expositivos acessíveis no mapa. Na OmniCloud, medir aproximação, entrada, interior e vista de volta para a Gallery, em trechos distintos se necessário. Anotar portas ou áreas inacessíveis.
- Registrar média, mediana, P95/P99 e número de intervalos válidos. Registrar CPU de atualização, despacho de física e submissão de render separadamente. Registrar GPU do bloco de render com cobertura de consultas. Registrar draw calls, triângulos, geometrias e texturas. Geometrias e texturas são contagens de recursos, sem estimativa de VRAM.
- Encerrar e confirmar a mensagem de salvamento a cada trecho. Reabrir o histórico e registrar o ID, ou data/hora e build. Tratar a primeira passagem como exploratória. Repetir janelas críticas antes de atribuir diferenças a uma mudança de build ou asset.

[Contrato do profiler](../CONTRATO-MEDICOES-PROFILER-XEPA.md) · [Referência da cena](../insumos/xepa-planta-revisada-publicacao.json) · [Portas da Gallery](texturas-e-visibilidade-galerias-2026-11-30.md)


## Verificação na sala

Captura de 30/11/2026 às 18:30:02 (São Paulo), experimento 5, build hub-068cacd85dfcc8589948. Navegador integrado do Codex em Windows, desktop direto, buffer 1093 × 901. Amostra curta após entrar, com avatar parado no ponto inicial e dois participantes exibidos. Cache e modelo da GPU não foram registrados. Esta é uma verificação funcional em sala. As caminhadas posteriores estão registradas abaixo.

- Intervalo de quadro: média 17,54 ms, mediana 16,7 ms, P95 16,9 ms, P99 33,4 ms, 247/248.
- Atualização no thread principal: média 5,07 ms, mediana 4,8 ms, P95 7,6 ms, P99 8,8 ms, 248/248. Despacho de física: média 0,07 ms, mediana 0,1 ms, P95/P99 0,2 ms, 248/248.
- Render no thread principal: média 9,04 ms, mediana 8,45 ms, P95 13,1 ms, P99 15,5 ms, 248/248.
- GPU do bloco de render: média 8,9 ms, mediana 8,72 ms, P95 11,43 ms, P99 11,9 ms, 62/248 (25%).
- Contadores: 721 draw calls, mediana de 135.180 triângulos por quadro, 355 geometrias e 171 texturas. Todos com 248 amostras.

A confirmação de salvamento apareceu na sala. O histórico reabriu a captura e exibiu sua análise com CPU, GPU e contadores. O overlay de desenvolvimento exibiu avisos de ResizeObserver ao abrir o painel e pôde ser dispensado. A referência histórica do piloto Data Center usa outro percurso e buffer, por isso os números não sustentam comparação direta.


## Caminhadas com o avatar

Três capturas de 30/11/2026, horário de São Paulo, reabertas no Admin da sala jppNfDz. Build hub-068cacd85dfcc8589948, navegador integrado do Codex em Windows, modo direto, buffer 1093 × 901, mesma sessão após carregamento da cena e dois participantes exibidos. GPU física e cache HTTP não foram verificados. Para chegar aos pontos de partida dos edifícios, usei estações de teletransporte antes das capturas. As entradas foram feitas a pé. Cada trecho foi medido uma vez e inclui pequenas pausas de operação. A Gallery inclui a parada junto à escultura para contorná-la.

Na ordem média, mediana, P95, P99 e amostras válidas:

- **18:32:40 · Rua, do ponto inicial em direção ao cruzamento.** Dois trechos de W, 3,2 e 5,5 s. Quadro 17,60 / 16,7 / 33,3 / 33,4 ms, 842/843. CPU de atualização 7,73 / 7,4 / 10,9 / 12,3 ms e CPU de render 8,29 / 8 / 11,1 / 12,2 ms, 843/843. GPU 7,63 / 7,5 / 9,9 / 11,13 ms, 211/843. Medianas de 720 draw calls, 134.960 triângulos, 355 geometrias e 171 texturas.
- **18:34:28 · OmniCloud, estação (344, 134) até o corredor dos racks.** W por 11,2 s. Quadro 19,96 / 16,7 / 33,4 / 33,5 ms, 603/604. CPU de atualização 8,06 / 7,75 / 11,3 / 12,6 ms e CPU de render 9,96 / 9,7 / 13,6 / 15 ms, 604/604. GPU 13,01 / 11,14 / 12,53 / 88,8 ms, 151/604. Medianas de 970 draw calls, 590.561 triângulos, 385 geometrias e 171 texturas.
- **18:35:12 · Xepa Gallery, estação (0, 85) até a área Pedro Leobons.** W, contorno da escultura pela direita e avanço pela entrada, com 33,6 s de comandos. Quadro 22,59 / 16,7 / 33,4 / 33,5 ms, 1912/1913. CPU de atualização 8,41 / 8,2 / 11,6 / 13,3 ms e CPU de render 13,16 / 12,7 / 18 / 20,5 ms, 1913/1913. GPU 13,78 / 12,3 / 20,55 / 21,98 ms, 478/1913. Medianas de 1.004 draw calls, 190.146 triângulos, 647 geometrias e 171 texturas.

O despacho de física teve mediana de 0,1 ms e P95/P99 de 0,2 ms nos três trechos, com cobertura integral. O tempo de GPU cobre o bloco de render com cerca de 25% de cobertura. CPU e GPU podem se sobrepor. A Gallery teve maior custo recorrente de render em CPU e GPU nessa passagem. A OmniCloud submeteu mais triângulos e teve o maior P99 de GPU, resultado que requer repetição para localizar a causa. As três capturas são comparáveis como observações exploratórias da mesma sessão, com percursos e durações diferentes. Elas não isolam o custo de obras ou materiais individuais.
