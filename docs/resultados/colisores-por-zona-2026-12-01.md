# Colisores estáticos por zona

**1 de dezembro de 2026 · Ensaio sintético**

O streaming da sala já carrega e descarta GLBs por posição, com limites distintos de entrada e saída. As zonas visuais não alteram os bloqueadores. Nas demais, a entrada ou saída reconstrói os bloqueadores de parede. A cena carrega a malha de navegação da base. O ensaio isolou o custo de manter ou trocar grupos estáticos no Jolt antes de ligar essa operação ao streaming.

Windows, Intel Core i7-4790K, Node v25.8.1 e Jolt Physics.js 1.1.2 single-thread. Cada zona contém 250 placas, duas faces por colisor, e a mesma disposição geométrica nas quatro condições. A série alterna três zonas em 48 posições por rodada, 47 trocas, com três repetições por condição e ordem alternada. Ao trocar, a zona seguinte entra antes de descartar a anterior. O runner verifica contato em ambos os lados e, no mundo compartilhado, confirma a ausência do colisor anterior após a remoção. O cronômetro inclui ativação, consultas da transição e descarte. A medida de memória é a redução de bytes livres informada pelo alocador do WASM em relação à inicialização. Ela mede a alocação interna observada, com escopo diferente da memória total do processo.

- **Mundos separados, zonas residentes.** Pico de 57,97 MiB. P95 de troca de posição 0,05 / 0,01 / 0,01 ms.
- **Mundos separados, ativação por zona.** Pico de 38,64 MiB, com 19,32 MiB após cada descarte. P95 de transição 6,05 / 5,63 / 5,51 ms.
- **Mundo compartilhado, zonas residentes.** Pico e regime estável de 19,52 MiB. P95 de troca de posição 0,03 / 0,02 / 0,01 ms.
- **Mundo compartilhado, ativação por zona.** Pico de 19,45 MiB e 19,38 MiB em regime estável. P95 de transição 4,64 / 4,11 / 4,48 ms. P99 de 4,87 / 5,58 / 7,49 ms. Depois de descartar todos os grupos e o mundo, a diferença de bytes livres ficou em 168 bytes nas três rodadas.

O mundo compartilhado removeu a maior parte do custo de memória observado. Dentro desse mundo, ativar colisor por zona economizou apenas 0,14 MiB em regime estável para as 750 placas e acrescentou cerca de 4 ms no P95 da transição. Num quadro de 60 FPS, o orçamento total é 16,67 ms. A decisão é manter a política atual da sala e levar adiante o mundo compartilhado como hipótese para malhas reais mais pesadas. Esse passo requer medir o efeito de antecipar ou dividir a ativação antes que o avatar cruze a porta.

Esta série verificou colisores estáticos e continuidade de contato por sondas. FPS, P99 de quadro, memória total, corpos dinâmicos e passagens reais pela OmniCloud e galerias permanecem sem validação neste cenário. Persistência no Admin fica pendente para a rodada de navegador com o profiler da sala. As medições anteriores de carga concorrente usaram outro protocolo. [Série bruta](colisores-por-zona-2026-12-01.json) · [Contrato](../CONTRATO-MEDICOES-PROFILER-XEPA.md)
