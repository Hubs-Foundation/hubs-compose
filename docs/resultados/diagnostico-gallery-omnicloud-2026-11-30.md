# Diagnóstico da Gallery e OmniCloud

30/11/2026 · [Admin da cidade jppNfDz](https://hubs.local:4000/admin#/performance?room=jppNfDz) · experimento 7 · build hub-068cacd85dfcc8589948 · navegador integrado do Codex no Windows · desktop direto · dois participantes exibidos · buffer 1093 × 901 salvo onde indicado. Sessão após carregar e entrar, sem controle do cache HTTP. Modelo da GPU, cadência física da tela e hash servido não confirmados. A cadência dominante registrada foi 16,7 ms. Referência anterior [caminhadas](perfil-por-local-xepa-2026-11-30.md). [Protocolo](plano-diagnostico-gallery-omnicloud-2026-11-30.md).

## Trechos reabertos no Admin

Horários de São Paulo. Quadro em média / mediana / P95 / P99 (ms) e cobertura. CPU de atualização / CPU de render em P95. GPU em P95 / P99 e cobertura. Chamadas e triângulos são medianas.

| Hora e trecho | Quadro · cobertura | CPU | GPU · cobertura | Chamadas / triângulos |
| --- | --- | --- | --- | --- |
| 19:43:53 · Rua, W 8,7 s | 17,89 / 16,7 / 33,3 / 33,4 · 530/531 | 11,3 / 11,8 | 10,27 / 11,78 · 133/531 | 717 / 134.960 |
| 19:44:50 · Omni, estação (344, 134), W 5,4 s | 26,25 / 16,7 / 33,4 / 116,6 · 233/234 | 12,6 / 16,0 | 14,02 / 119,53 · 58/234 | 1.017 / 613.133 |
| 19:44:58 · Omni, soleira e início dos racks, W 5,8 s | 20,46 / 16,7 / 33,4 / 50,0 · 316/317 | 11,9 / 13,8 | 12,56 / 116,66 · 79/317 | 907 / 455.467 |
| 19:45:10 · Omni, vista longitudinal fixa ~30 s | 20,47 / 16,7 / 33,4 / 33,5 · 1514/1515 | 13,1 / 15,8 | 13,25 / 37,70 · 379/1515 | 850 / 380.818 |
| 19:45:43 · Omni, giro de 180° em quatro passos de Q | 37,29 / 33,3 / 66,7 / 200 · 59/60 | 16,6 / 25,2 | 57,01 / 57,01 · 15/60 | 918 / 479.486 |
| 19:45:51 · Omni, saída de frente, W 11,2 s | 31,52 / 33,3 / 50,0 / 50,1 · 386/387 | 15,8 / 24,5 | 18,78 / 20,80 · 97/387 | 1.031 / 451.009 |
| 19:46:11 · Gallery, estação (0, 85) até escultura, W 16 s | 24,62 / 16,7 / 33,4 / 50,1 · 698/699 | 13,3 / 23,1 | 24,20 / 28,16 · 175/699 | 1.004 / 192.116 |
| 19:46:30 · Gallery, contorno e soleira, D 1,6 s e W 11,5 s | 22,48 / 16,7 / 33,4 / 33,5 · 625/626 | 11,5 / 17,7 | 15,34 / 19,50 · 157/626 | 938 / 178.529 |
| 19:46:51 · Gallery, vista fixa para Pedro Leobons ~15 s | 20,98 / 16,7 / 33,4 / 33,4 · 753/754 | 10,8 / 15,9 | 13,63 / 16,11 · 189/754 | 929 / 177.464 |
| 19:47:19 · Gallery, caminhada dentro de Pedro Leobons | 21,02 / 16,7 / 33,4 / 33,4 · 356/357 | 10,8 / 16,5 | 13,80 / 15,10 · 89/357 | 864 / 177.461 |

A física teve P95 entre 0,1 e 0,2 ms nas capturas desta rodada. CPU e GPU podem trabalhar em paralelo. GPU mede o bloco de render com cobertura de cerca de um quarto dos quadros. No giro, o P99 de quadro e P95/P99 de GPU representam os valores mais extremos de amostras pequenas. Entrada fria, reentrada controlada, rua final e salas do fundo ficaram pendentes.

## A/B de buffer na vista fixa no interior da Gallery

Mesma posição, olhando as obras na área Pedro Leobons. Alterei o viewport preservando aproximadamente o aspecto. O Admin confirmou 1093 × 901 (A) e 820 × 676 (B), cerca de 44% menos pixels. Medianas de 1.046 chamadas e cerca de 337 mil triângulos em todas as janelas. Janelas planejadas de ~6 s. A ordem final foi A1/B1/B2/A2/A3/B3. Uma tentativa intermediária de A2 cujo botão de encerramento não reapareceu foi excluída do conjunto.

| Hora · condição | Quadro média / mediana / P95 / P99 · cobertura | Render CPU P95 | GPU P95 / P99 · cobertura |
| --- | --- | --- | --- |
| 19:47:36 · A1 | 21,74 / 16,7 / 33,4 / 33,4 · 309/310 | 16,5 | 15,12 / 17,05 · 78/310 |
| 19:47:44 · B1 | 21,20 / 16,7 / 33,4 / 33,4 · 316/317 | 16,0 | 14,58 / 15,66 · 79/317 |
| 19:47:52 · B2 | 22,54 / 16,7 / 33,4 / 33,5 · 298/299 | 17,6 | 13,88 / 17,83 · 75/299 |
| 19:48:16 · A2 | 21,81 / 16,7 / 33,4 / 33,5 · 408/409 | 16,8 | 14,45 / 16,40 · 102/409 |
| 19:48:26 · A3 | 22,55 / 16,7 / 33,4 / 33,5 · 303/304 | 17,6 | 15,71 / 17,01 · 76/304 |
| 19:48:36 · B3 | 23,87 / 16,7 / 33,4 / 33,8 · 294/295 | 19,1 | 15,76 / 17,39 · 74/295 |

Mediana dos P95 GPU A/B de 15,12 / 14,58 ms. Quadro P95 de 33,4 ms nas seis janelas. As faixas se sobrepõem. A redução de resolução não mostrou ganho reproduzível de cadência no ponto medido. O teste de escala foi no interior e não cobre a aproximação, onde a GPU foi mais cara. O viewport foi restaurado.

## Decisão

**Gallery.** A aproximação à escultura foi mais cara em CPU e GPU que os trechos medidos após a soleira. Isolar primeiro as camadas visuais da escultura em bancada, preservando colisão e enquadramento, e repetir o teste de resolução nessa aproximação. Em paralelo, inventariar as chamadas da vista interior, onde a redução de pixels deixou mais de mil chamadas por quadro. Mapear e testar a visibilidade das salas do fundo antes de decidir sobre streaming ou batching.

**OmniCloud.** Picos de GPU acima de 100 ms reapareceram nas janelas de movimento da entrada. A vista fixa ainda teve cauda de GPU de 37,7 ms, com quadro P99 de 33,5 ms. O resultado por si só não identifica periodicidade ou origem. O giro exploratório e a saída tiveram custo alto de CPU de render. Priorizar traço temporal da primeira entrada e da reentrada, com eventos de visibilidade e upload e a mesma trajetória. Verificar a cadência R02 no cliente da cidade antes de comparar pausa de upload. Usar saída e giro repetido para validar um candidato de lotes por fileira.

As conclusões por trecho são exploratórias e cada travessia foi medida uma vez nesta rodada. A/B de visibilidade, escultura, telas e instancing ainda não executados. Capturas confirmadas no histórico do Admin por horário e build.
