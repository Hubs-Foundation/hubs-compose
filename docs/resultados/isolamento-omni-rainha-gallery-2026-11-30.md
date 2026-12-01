# Isolamento da OmniCloud e da Rainha da Paz na vista da escultura

O interior da OmniCloud foi o grupo que mais afetou a vista. Ocultá-lo reduziu as chamadas de desenho de 1.445 para 480 e a geometria submetida de 908.880 para 355.156 triângulos por quadro. O P95 ficou em 16,8 ms nas três repetições. Ocultar as obras da Rainha retirou seis chamadas e manteve a contagem de triângulos próxima à referência. Os tempos de quadro melhoraram em relação à mediana da referência, com dispersão suficiente para tratar o efeito como exploratório.

## Protocolo

Sala local `mGXpv4X`, cena `4uaXfWc`, GLB SHA-256 `c86602f0de224102b9bf402e9b7fdb6c017056569ba25413897c20663824b5c1`, bundle instrumentado `hub-c428f1ec64e82b9dbb2d.js`. Chrome 158 integrado ao Codex, Windows, GTX 650 via ANGLE/D3D11, buffer 1332 × 805 durante as nove janelas, sem XR, lobby com um participante indicado. Ensaio em regime residente, com alvo de 16,7 ms por quadro. Tempos medidos por `requestAnimationFrame`, sem instrumentação exclusiva de GPU ou CPU.

Mesma câmera da vista 1 do [teste das duas vistas](vistas-escultura-gallery-2026-11-30.md), posição (−7,5; 2,15; 64,5), alvo (0,108; 2,25; 68,20), escultura ativa. Descartados três segundos de estabilização antes de cada janela de aproximadamente seis segundos. Nenhum quadro foi rejeitado pelo filtro de posição.

- **Base** com a cena inteira visível.
- **Omni** com ocultação temporária de 107 nomes de nós, incluindo equipamentos, racks, telas, pulsos, iluminação interna e mobiliário. A seleção preservou a fachada, a cobertura, a rampa, a marca exterior e os itens externos. Malhas compartilhadas de arquitetura, sinalização e vegetação foram mantidas quando também compõem o exterior.
- **Rainha** com ocultação apenas dos dois nós de imagens `ORIG__Plane010` e `ORIG__Plane012`, identificados pelos materiais de obras e painéis. Edifício, piso, vegetação, móveis e decoração permaneceram visíveis.

Todas as variantes usaram a mesma cena. A ocultação foi temporária, com os recursos residentes e sem ativar `xepa_zones`. O custo de sistemas que continuaram atualizando objetos ocultos ainda integra o intervalo de quadro.

## Resultados em ordem de execução

Cada linha mostra amostra, P50/P95/P99 em ms, medianas de chamadas e triângulos, e quantidade de intervalos acima de 25 ms.

1. Base · 138 · 33,3/133,6/233,3 · 1.445 · 908.976 · 84.
2. Omni · 354 · 16,7/16,8/33,3 · 480 · 355.156 · 4.
3. Rainha · 242 · 16,7/49,9/83,4 · 1.439 · 909.152 · 89.
4. Rainha · 214 · 16,8/50,1/116,7 · 1.439 · 908.864 · 101.
5. Base · 120 · 33,4/150,0/199,9 · 1.445 · 908.880 · 103.
6. Omni · 360 · 16,7/16,8/16,8 · 480 · 355.156 · 0.
7. Omni · 358 · 16,7/16,8/16,8 · 480 · 355.156 · 2.
8. Rainha · 232 · 16,8/33,4/100,0 · 1.439 · 908.768 · 108.
9. Base · 228 · 16,8/33,5/100,0 · 1.445 · 908.880 · 106.

Medianas dos P95/P99 por condição: base 133,6/199,9 ms, Omni 16,8/16,8 ms, Rainha 49,9/100,0 ms. A diferença da Omni repetiu nas três janelas e acompanhou uma redução de 67% nas chamadas e 61% nos triângulos. Os dados sustentam priorizar o interior da OmniCloud. Para atribuir o custo a um subsistema, ainda é necessário testar racks, iluminação, telas e pulsos separadamente.

As nove janelas foram salvas como resumos documentados no [Admin da sala piloto](https://hubs.local:4000/admin#/performance?room=mGXpv4X), IDs 87 a 95 verificados por leitura do banco. A instrumentação temporária foi retirada.
