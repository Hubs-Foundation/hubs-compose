# Preparação de colisores antes da travessia

**1 de dezembro de 2026 · Ensaio sintético**

O cenário usa o mesmo runtime Jolt versionado e as mesmas três zonas com 250 colisores estáticos do [ensaio anterior](colisores-por-zona-2026-12-01.md). Windows, Intel Core i7-4790K e Node v25.8.1. O comparador contemporâneo ativa a próxima zona em uma chamada antes de descartar a anterior. O candidato prepara cinco lotes de 50 em turnos separados do event loop. O cronômetro de travessia do candidato começa após os lotes. Cada condição teve três repetições, com 47 trocas por repetição e ordem alternada.

- **Ativação imediata.** P95 na passagem de 8,99 / 4,61 / 6,50 ms. P99 de 13,20 / 5,69 / 7,03 ms.
- **Ativação antecipada.** P95 na passagem de 0,24 / 0,30 / 0,38 ms. O P95 dos lotes individuais foi 1,05 / 0,85 / 1,14 ms. O P95 da soma dos cinco lotes por troca foi 4,84 / 3,93 / 5,58 ms.

As 141 passagens antecipadas mantiveram o piso da zona de partida durante todos os lotes e detectaram o último colisor da zona de chegada antes de liberar a antiga. O pico de alocação interna do WASM permaneceu próximo de 19,45 MiB nas duas condições.

A antecipação redistribuiu o custo em vez de eliminá-lo. O resultado justifica experimentar lotes sob um orçamento de quadro, com margem entre a distância para preparar e o limite de ativação. Nesta rodada, `setImmediate` cedeu turnos do Node. FPS, tempo de quadro real, GPU e memória total ficaram fora da coleta. A persistência no Admin depende do ensaio de navegador. [Série bruta](colisores-em-lotes-2026-12-01.json) · [Contrato do profiler](../CONTRATO-MEDICOES-PROFILER-XEPA.md)
