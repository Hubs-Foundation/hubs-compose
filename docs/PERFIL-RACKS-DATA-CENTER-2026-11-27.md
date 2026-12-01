# Perfil dos racks do Data Center

**27 de novembro de 2026 · Piloto v4**

## Referência medida

Sala piloto `nmSKpn8`, Windows, Chromium headless com aceleração ANGLE/D3D11 na GeForce GTX 650 e viewport de 1472 × 769. O bundle servido foi `hub-27cb52967d09ebe4e8b5.js`, diferente do bundle da medição v6. Os SHA-256 da base e do pacote dos racks conferiram com a publicação v5. Nenhuma publicação ou dependência foi alterada.

O avatar foi posicionado em `x=344, z≈127`, orientado para os racks, e avançou com W ou Shift+W até `z≥166,4`. A medição usou os intervalos de `requestAnimationFrame`, a posição do avatar e os contadores do renderer. Cada p95 abaixo é a mediana dos p95 de três passagens por velocidade. Houve uma pessoa na sala por sessão. [Publicação v5](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v5.md) · [Comparação v6](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v6.md)

- **Cache desativado, caminhada/corrida.** P95 de 16,8/33,2 ms na aproximação, 66,7/66,7 ms na soleira e 50,1/50,1 ms no interior. Na janela de 1,2 s com o avatar parado após a travessia, o p95 ficou em 50,1/33,4 ms. O p99 observado na soleira variou de 83,4 a 166,6 ms entre as seis passagens.
- **Transferência.** O pacote foi transferido por inteiro nas seis passagens, em 283,5–688,2 ms. A resposta terminou entre `z=148,1` e `z=154,2`, antes da soleira começar em `z=155`. Em uma corrida, o contador no meio da janela da soleira ainda indicava cerca de 206 mil triângulos, frente a cerca de 605–611 mil nas demais travessias. Isso é compatível com uma revelação tardia. Os dados de rede não medem o fim da decodificação ou do upload para a GPU.
- **Cache padrão.** Cinco passagens adicionais registradas, três caminhadas e duas corridas, voltaram a transferir os 6,68 MB. O servidor responde com `Cache-Control: max-age=0, private, must-revalidate`. Esta rodada mede revisitas com a configuração padrão do navegador. A janela parada após cada entrada mede a condição com a cena residente.

## Isolamento com a cena residente

Em uma sessão independente, depois de caminhar até o interior, alternei a visibilidade das malhas do pacote em memória, com a câmera e o avatar parados. Os monitores e pulsos residentes da cena base continuaram ativos. Após 350 ms de estabilização, foram amostradas janelas de 1,7 s, três por condição. A visibilidade original foi restaurada ao final.

- **Malhas visíveis.** 932 draw calls e cerca de 453 mil triângulos por quadro. P95 de 83,3, 50,1 e 66,6 ms.
- **Malhas ocultas.** 769 draw calls e cerca de 195 mil triângulos por quadro. P95 de 66,7, 66,8 e 33,4 ms.

Ocultar o pacote removeu 163 draw calls e cerca de 258 mil triângulos por quadro nessa vista, mas as medianas do p95 ficaram praticamente iguais. O ensaio confirma a contribuição visual do pacote. A variação entre janelas ainda impede atribuir os tempos de quadro à geometria ou estimar o ganho de simplificá-la. Instrumentar CPU e GPU em janelas mais longas, incluindo um teste separado dos monitores e pulsos, antes de decidir por uma mudança de produção.

## Inventário do pacote

O GLB de 6.676.392 bytes contém 74 nós, 30 malhas e zero imagens. Nos nós que referenciam malhas foram contabilizadas 233 ocorrências de primitivas e 376.024 triângulos antes do culling. Nenhuma primitiva usa material com transmissão ativa ou modo alpha diferente de `OPAQUE`. O pacote não declara Draco, Meshopt, KTX2 ou LOD. Treze malhas são referenciadas mais de uma vez e respondem por 216 ocorrências de primitivas. Agrupar todas as repetições compatíveis representaria até 162 submissões a menos no inventário estático, dependendo de culling, materiais e passes reais. Esse número é um teto teórico.

## CPU e GPU com câmera fixa

Mesmo piloto e GTX 650, em `x=344, z≈166,9`, no renderer WebGL direto. Foram três janelas intercaladas de 4,5 s por condição, após 900 ms de estabilização. A intervenção foi temporária no navegador e deixou os demais grupos ativos. CPU é o tempo decorrido no callback de quadro que chamou o renderer, incluindo esperas síncronas. GPU foi medida com `EXT_disjoint_timer_query_webgl2` em volta de `renderer.render`, com consulta assíncrona e sem descontinuidades reportadas. O p95 de cada condição é a mediana dos três p95.

- **Tudo visível.** P95 de quadro de 33,4 ms, CPU de 19,1 ms e GPU de 44,4 ms. Cerca de 934 draw calls e 454 mil triângulos.
- **Só as malhas do pacote ocultas.** P95 de quadro de 16,8 ms, CPU de 21,4 ms e GPU de 44,5 ms. Cerca de 769 draw calls e 195 mil triângulos.
- **Só as quatro telas R02 ocultas.** P95 de quadro de 16,8 ms nas três janelas, CPU de 18,8 ms e GPU de 16,2 ms. Cerca de 932 draw calls e 454 mil triângulos.
- **Só os pulsos ocultos.** P95 de quadro de 33,4 ms, CPU de 23,4 ms e GPU de 44,7 ms. Cerca de 933 draw calls e 422 mil triângulos.

As telas produziram a queda mais consistente na cauda de GPU, com contagem de triângulos praticamente igual. O isolamento desativa tanto o desenho das telas quanto o repintar periódico que depende da visibilidade. O teste de frequência de atualização abaixo ajuda a distinguir os efeitos.

## Ordem de aplicação

### Primeiro candidato · atualizações automáticas dos monitores

Em uma segunda sessão, mantive as quatro telas visíveis e limitei temporariamente a marcação `CanvasTexture.needsUpdate` a uma vez por segundo por tela. O código de pintura continuou rodando. Alternei referência e limite em três janelas de 4,5 s por condição, com a mesma câmera daquela sessão. A referência aceitou 92 marcações por janela nas quatro telas. O limite aceitou 16–20 e suprimiu 72–76.

- **Referência, cerca de 5 Hz por tela.** P95 de quadro de 50,1 ms, CPU de 33,3 ms e GPU de 74,2 ms.
- **Limite de 1 Hz por tela.** P95 de quadro de 33,4 ms, CPU de 27,2 ms e GPU de 17,7 ms. A mediana de GPU permaneceu próxima de 15 ms e as duas condições mantiveram 933 draw calls e cerca de 454 mil triângulos.

O limite em memória identifica a cadência das atualizações como primeira oportunidade para reduzir os picos. Implementar 1 Hz **no repintar automático** da bancada experimental, mantendo repintura imediata após clique e ao voltar a exibir a tela. O teste em memória também limitava cliques, então a resposta imediata é um critério de aceitação do candidato. Comparar a travessia e o perfil parado, testar relógio, camadas e controles das quatro telas e confirmar o resultado em celular. O teste de frequência foi revertido ao encerrar a sessão. [Runtime do monitor](../../assets/data_center/hubs/runtime-pilot.mjs)

### Candidato implementado

O runtime usa 1 Hz para repintura automática, suspende a pintura enquanto a tela está oculta e atualiza no primeiro tick visível. Os handlers de clique continuam repintando na hora. Um teste do módulo com Three.js e os dados canônicos confirmou esses comportamentos, além do reinício do relógio e da restauração do material ao descartar o piloto.

O ambiente local recompilou e serviu o bundle `hub-d9542561daac3ee07857.js` na sala piloto. Com cache desativado e a GTX 650, foram repetidas três caminhadas e três corridas. A mediana dos p95 na soleira passou de 66,7/66,7 para 33,4/16,9 ms e no interior de 50,1/50,1 para 33,4/33,4 ms, sempre caminhada/corrida. A diferença na soleira durante a corrida deve ser lida com cautela porque uma passagem registrou parte da janela antes da revelação dos racks. Na aproximação, o p95 da caminhada variou de 16,8 a 33,4 ms. Cada uma das quatro telas avançou exatamente três versões de textura em 3,15 s com o avatar parado no interior. A comparação foi feita em sessões sucessivas, com builds diferentes e sem um celular físico. A cena piloto permaneceu a mesma.

### Geometria e instancing

Se o perfil em GPU mostrar custo de geometria, começar pelas malhas densas do núcleo que aparecem quatro vezes. A maior, de borracha, tem 30.945 triângulos por ocorrência e sete primitivas. A de turquesa tem 14.580 por ocorrência e quatro primitivas. Medir um candidato com simplificação visual nessas duas malhas, mantendo silhuetas, transformações, materiais e grupos de interação. Avaliar instancing por conjunto de racks em uma variante separada se o perfil indicar custo relevante de submissão. A implementação atual agrupa apenas filhos diretos marcados e desativa culling no lote, então o agrupamento precisa preservar a granularidade de visibilidade. A repetição de geometrias por referência já existe no GLB. Instancing reduz submissões, enquanto simplificação reduz triângulos efetivamente processados.

Repetir o percurso com a mesma build e o mesmo manifesto, substituindo apenas o GLB dos racks no candidato. Comparar p95/p99 na soleira e no interior e verificar que portaria, navmesh, quatro telas e pulsos preservam o comportamento. Medir em celular antes de promover a revisão.

A decisão de manter a repintura automática em 1 Hz está registrada em [Decisão de desempenho dos monitores R02](resultados/decisao-desempenho-monitores-r02.md).
