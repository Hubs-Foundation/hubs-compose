# Teste Rainbow-passion no Hubs

30/11/2026 · [Admin A](https://hubs.local:4000/admin#/performance?room=AmaW8r5) · [Admin B](https://hubs.local:4000/admin#/performance?room=uZoZZV4). Controle, cena K6FXxSu, GLB f0b8d6686343e39d8a89936e384e398c8282d96afbe69813f1d095fe281415c9. Variante, cena eHgrrDA, GLB ac8421ab79992b2568d70df694dc0fe04b5ff24360b781dfda77afd4a172bc32. Servidor conferiu o hash do controle no armazenamento e o hash da variante antes do upload. As duas cenas carregaram e permitiram caminhar até a Gallery. [Validação do GLB](candidato-rainbow-passion-2026-11-30.md).

Build hub-068cacd85dfcc8589948, navegador integrado do Codex no Windows, modo direto, buffer 1280 × 720. Um avatar de teste, áudio silenciado. Após chegar à estação do Festival, teletransporte para Xepa Gallery, aproximação à escultura, contorno pela direita, entrada e câmera parada diante do painel Pedro Leobons. Enquadramento ajustado por referência visual, com diferenças residuais de posição. Coleta de ~7 s por janela em cena já carregada. Cache HTTP e modelo da GPU não confirmados. Rodada exploratória em blocos A e B, sem alternância. A primeira série B saiu em 1280 × 976 (capturas 77 a 79) e foi excluída da comparação. Capturas abaixo confirmadas e reabertas no Admin. O viewport temporário foi restaurado.

| Captura · hora São Paulo | Quadro média / mediana / P95 / P99 (ms) · cobertura | CPU render P95 / P99 | GPU render P95 / P99 · cobertura | Chamadas / triângulos medianos |
| --- | --- | --- | --- | --- |
| A1 · 74 · 20:09:17 | 18,48 / 16,7 / 33,4 / 33,4 · 396/397 | 16,2 / 18,5 | 14,59 / 18,58 · 99/397 | 936 / 178.831 |
| A2 · 75 · 20:09:25 | 18,09 / 16,7 / 33,3 / 33,4 · 409/410 | 15,9 / 19,6 | 13,48 / 14,34 · 103/410 | 936 / 179.023 |
| A3 · 76 · 20:09:33 | 17,59 / 16,7 / 33,3 / 33,4 · 415/416 | 14,9 / 18,5 | 12,81 / 14,09 · 104/416 | 936 / 179.071 |
| B1 · 80 · 20:14:44 | 22,71 / 16,7 / 33,4 / 33,5 · 342/343 | 16,3 / 20,3 | 14,54 / 15,81 · 86/343 | 921 / 178.947 |
| B2 · 81 · 20:14:53 | 20,99 / 16,7 / 33,4 / 33,5 · 370/371 | 16,0 / 18,5 | 14,14 / 14,91 · 93/371 | 921 / 178.947 |
| B3 · 82 · 20:15:02 | 20,57 / 16,7 / 33,4 / 33,5 · 376/377 | 15,2 / 17,8 | 14,06 / 16,88 · 94/377 | 921 / 178.947 |

Foram observadas 15 chamadas a menos por quadro na vista piloto, cerca de 1,6% do total do controle. Como a câmera foi alinhada visualmente, a diferença não isola todas as 15 chamadas como efeito do merge. Mediana dos P95 de quadro A/B 33,3 / 33,4 ms, CPU render 15,9 / 16,0 ms e GPU 13,48 / 14,14 ms. O tempo médio de quadro ficou maior em B em todas as janelas. A rodada não demonstrou ganho de fluidez nem isola a causa dessa diferença.

Decisão: manter a variante em piloto. Para validar a economia atribuível ao merge, repetir com câmera fixada por coordenada/orientação e ordem intercalada, incluindo trechos em que as partes espalhadas da obra saem do campo de visão. O merge preserva as faces e pode ampliar o volume de descarte do objeto.

## Teste de encerramento com câmeras fixas

Sala B `uZoZZV4`, cena `eHgrrDA`, mesmo GLB da variante acima, build instrumentada `hub-56b36047d39bbfcf2766.js`. Chrome 158 integrado ao Codex, Windows, GTX 650 via ANGLE/D3D11, buffer de 1332 × 805 em todas as janelas, sem XR, lobby em regime residente. Não foram medidos CPU e GPU separadamente. A referência A foi reconstruída no cliente a partir dos 26 intervalos originais de seis índices. Cada parte teve seu próprio volume de frustum. B usou a malha unificada publicada. Mesma geometria, material, UVs e cena nas alternâncias. Intervalo de quadro por `requestAnimationFrame`, alvo de 16,7 ms, aproximadamente quatro segundos por janela após 1,5 s de estabilização. Nenhum quadro foi rejeitado pelo filtro de posição.

A câmera 1 ficou em (−35,2; 4,1; 17,4), mirando (−35,2; 4,9; 8,4). A câmera 2 ficou em (36,5; 4,2; 38), mirando (36,5; 5,1; 46,7). Abaixo, a sequência registra amostras, P50/P95/P99 em ms, chamadas totais, triângulos totais e chamadas da obra (medianas por janela).

1. Vista 1 A · 186 · 16,7/33,4/33,5 · 820 · 174.577 · 7.
2. Vista 1 B · 196 · 16,7/33,4/33,4 · 814 · 174.423 · 1.
3. Vista 1 B · 237 · 16,7/16,8/33,3 · 814 · 174.615 · 1.
4. Vista 1 A · 203 · 16,7/33,4/33,5 · 820 · 174.481 · 7.
5. Vista 1 A · 165 · 16,7/33,4/50,1 · 820 · 174.481 · 7.
6. Vista 1 B · 202 · 16,7/33,4/33,4 · 814 · 174.519 · 1.
7. Vista 2 B · 180 · 16,7/33,4/49,5 · 906 · 173.272 · 1.
8. Vista 2 A · 152 · 33,3/33,4/49,8 · 906 · 173.126 · 1.
9. Vista 2 A · 178 · 16,7/33,4/33,7 · 906 · 173.126 · 1.
10. Vista 2 B · 198 · 16,7/33,4/33,5 · 906 · 173.272 · 1.
11. Vista 2 B · 167 · 16,7/33,4/33,5 · 906 · 173.272 · 1.
12. Vista 2 A · 176 · 16,7/33,4/33,4 · 906 · 173.222 · 1.

A vista 1 confirmou seis chamadas a menos por quadro, de sete para uma na obra. Na vista 2, o descarte das peças separadas já deixava só uma chamada e a união não economizou chamadas. A mediana dos três P95 foi de 33,4 ms em todas as combinações de vista e variante. O teste conclui que houve uma pequena economia localizada de submissões, sem ganho sustentado de fluidez. A variante permanece como asset de referência, sem promoção para a versão atual da cidade.

As doze janelas foram salvas como resumos documentados no [Admin B](https://hubs.local:4000/admin#/performance?room=uZoZZV4), IDs 96 a 107, conferidos no banco. A sala B foi encerrada por modo de entrada `deny`, com a cena e o histórico preservados.
