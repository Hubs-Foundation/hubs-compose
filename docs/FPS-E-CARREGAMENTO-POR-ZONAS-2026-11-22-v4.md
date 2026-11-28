# Xepa World — monitores e pulsos na zona dos racks

**2026-11-22 · v4 · Horário de São Paulo**

Complementa o [relatório v3](FPS-E-CARREGAMENTO-POR-ZONAS-2026-11-22-v3.md). Origem `S2XJHr3`, sala `jppNfDz`, pacote `hubs@0.0.1`. Composição e cliente na branch `experiment/graphics-hybrid-rendering`, HEADs `a745f82d7a56cdfc79336f60a6d7b270d81e0e74` e `12406884e587cf246d25c132ef43a9407363d3a0`, respectivamente. Os builds de teste incluem alterações locais injetadas no Chrome. Windows, GTX 650, ANGLE/D3D11, buffer 1472 × 769 e um participante. A cena publicada permaneceu `S2XJHr3`.

## Alterações

- O [exportador](../../assets/integracao_omnicloud_3_2_7/exportar_piloto_porta_dc.py) aceita `--progressive --expanded --residents`. O manifesto dos racks associa as malhas marcadas com `rack_monitor_part` e o lote `XEPA_PULSE_BATCH` à visibilidade da zona. Os GLBs dos três pacotes são idênticos aos do v3. A base recebeu 72 bytes adicionais de manifesto, totalizando **81.485.960 bytes**, SHA-256 `0986f1b02221c2eee4490bd59119a982b5b9e8798d1ee46826d1ed1ae12c1c46`.
- O [carregador](../services/hubs/src/utils/zone-streaming.js) mantém os componentes residentes no grafo da cena e liga as malhas à revelação dos racks. O lote instanciado, criado após a carga do modelo, também é registrado. A saída pela grade oculta os residentes. A troca de cena restaura a visibilidade dos objetos antes de soltar as associações.
- O [componente de pulsos](../services/hubs/src/components/instanced-pulses.js) inicializa as matrizes uma vez e para de copiá-las ao lote enquanto está oculto. O clipe de origem continua no mixer. O [monitor](../../assets/data_center/hubs/runtime-pilot.mjs) oculta seus destaques e suspende a atualização do CanvasTexture enquanto a tela está invisível. A [ponte de interação](../../assets/data_center/hubs/aframe-pilot.mjs) impede que o proxy de controle VR receba interseções e ações de um alvo oculto.

## Ensaios no Hubs

- Quatro passagens de ida e volta, caminhada e corrida com resposta local e com 900 ms de atraso por pacote. Antes de entrar e após sair pela grade, **0 de 24 peças** de monitor eram visíveis e o lote de **672 instâncias** estava oculto. Dentro dos racks, as 24 peças estavam visíveis, incluindo **4 telas R02**. Os contadores das matrizes dos pulsos avançaram no interior. Os três pacotes descarregaram ao retornar à rua em todas as passagens.
- Na aproximação, a carga ficou entre 254.021 e 254.501 triângulos por quadro. Na comparação com cerca de 288 mil do v3, são aproximadamente **34 mil triângulos a menos por quadro**. Dentro dos racks, a carga permaneceu em **523–526 mil triângulos**. Nas quatro primeiras passagens, o trecho dos racks registrou **24,7–35,3 FPS**, com P95 de **66,9–99,9 ms**. O ensaio seguinte, usado para interação, teve execução mais rápida. Essa variação impede declarar ganho sustentado de FPS.
- O clique automatizado no Chrome acertou a tela `A__RACK_MONITOR_R02_SCREEN001` em duas passagens, uma caminhando sem atraso e uma correndo com 900 ms adicionais. O mesmo clique ficou sem ação fora do edifício, antes da entrada e após a saída. A proteção do proxy VR foi verificada para o estado oculto, com zero interseções no teste de bancada. Aceitação com headset continua pendente.

## Verificação das atualizações fora e dentro

No último ensaio, duas amostras separadas por 600 ms confirmaram que as quatro texturas das telas ficaram na mesma versão antes da entrada e depois da saída. Dentro dos racks, as quatro voltaram a atualizar e os quatro grupos de destaques estavam visíveis. A versão da matriz instanciada dos pulsos ficou estável na rua e após a saída, avançando de 20 para 40 entre as duas amostras internas. Esses contadores confirmam a suspensão das cópias de matrizes e dos repaints monitorados, sem medir o custo total de CPU ou o mixer do GLB.

## Situação da publicação

O vínculo dos residentes e a interação desktop passaram. O piloto ainda usa portas internas simuladas, e o P95 após abrir a zona dos racks segue acima de 16,7 ms. O próximo teste de publicação exige portas do modelo, repetição dos tempos dentro dos racks e aceitação das interações visíveis com mais de um participante. A revisão publicada continua `S2XJHr3`.
