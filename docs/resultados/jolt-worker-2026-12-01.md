# Ammo e Jolt em Workers no Chrome

**1 de dezembro de 2026 · Ensaio sintético exploratório**

O laboratório de física rodou em Windows x64, CPU Intel família 6 modelo 60, Chrome headless 158.0.8127.37, com perfil novo, acesso à rede interceptado e requisições externas bloqueadas. As requisições observadas para os dois módulos e os dois WASMs foram para a origem HTTP local. O cenário consistiu em caixas rígidas e piso, com uma página de controle e sem renderização da simulação. Sala, câmera, resolução do buffer 3D, GPU de renderização e ocupação não se aplicam.

A referência foi o Ammo do lockfile do cliente, revisão `a38109e87e300c820da14c9615be379caf03d77a`, e o candidato foi Jolt Physics.js 1.1.2 single-thread, WASM SHA-256 `13de99d6b111f8a9ed934d39bfa9093ea767e05a2cc1b30ff1025d5f175b5080`. Em cada condição, o laboratório criou um Worker novo, avançou a simulação em passos de 1/60 s e devolveu um buffer transferível com posições e rotações. A execução avançou o mais rápido que o Worker respondia. Foram 90 passos de aquecimento e 180 amostrados, em três rodadas com ordem alternada. As caixas adormecidas começaram sobre o piso. As ativas começaram acima do piso em colunas, com o adormecimento desabilitado. O teste verificou transformações finitas e a faixa de alturas final em cada execução.

## P95 da ida e volta por repetição

Valores em milissegundos, no formato Ammo → Jolt. O tempo inclui o passo, a leitura das transformações, a troca de mensagens e o agendamento nos dois lados.

- Piso apenas — 0,2 / 0,2 / 0,2 → 0,2 / 0,2 / 0,2
- 50 caixas adormecidas — 0,2 / 0,2 / 0,2 → 0,2 / 0,2 / 0,2
- 50 caixas ativas — 0,5 / 0,4 / 0,5 → 0,4 / 0,5 / 0,5
- 100 caixas adormecidas — 0,2 / 0,3 / 0,2 → 0,2 / 0,3 / 0,2
- 100 caixas ativas — 1,2 / 0,7 / 0,9 → 0,7 / 0,8 / 1,0
- 250 caixas adormecidas — 0,4 / 0,4 / 0,6 → 0,4 / 0,4 / 0,4
- 250 caixas ativas — 1,5 / 1,5 / 1,6 → 1,6 / 1,5 / 1,5
- 500 caixas adormecidas — 0,5 / 0,5 / 0,4 → 0,5 / 0,6 / 0,6
- 500 caixas ativas — 2,8 / 2,8 / 2,6 → 2,8 / 2,5 / 2,7

Com 500 caixas ativas, a média, a mediana, o P95 e o P99 do passo físico foram 1,873 / 1,8 / 2,4 / 2,7 ms no Ammo e 1,680 / 1,6 / 2,1 / 2,5 ms no Jolt, agrupando as três repetições. O P95 para extrair as transformações foi 0,3 ms no Ammo e 0,5 ms no Jolt. O P95 da ida e volta ficou em 2,8 e 2,7 ms, respectivamente, e o P99 ficou em 3,1 ms para os dois. Em cargas leves, os tempos se aproximaram da resolução de 0,1 ms do relógio observado no Chrome.

## Decisão

O Jolt local passou no navegador com acesso externo bloqueado. Com 500 caixas ativas, o passo físico foi mais rápido nas três rodadas, e o ganho de ida e volta variou de uma rodada a outra. Com 500 caixas adormecidas, o Jolt teve P95 de ida e volta maior em duas rodadas e igual na outra. A extração de transformações merece atenção antes do teste em sala.

As 9.720 amostras cobrem o passo, a leitura e a ida e volta no laboratório sintético. FPS, tempos de quadro da sala, GPU, travessia e entrada a frio do Hubs seguem pendentes. O Docker Engine estava indisponível e o ensaio não produz capturas de quadro do Hubs. A persistência da comparação em **Admin → Desempenho** fica pendente para a rodada integrada. [Amostras JSON](jolt-worker-2026-12-01.json) · [Plano](../PLANO-JOLT-PHYSICS-FPS.md)
