# OmniCloud 3.2.7 — o que dá para mitigar

Análise de 18/11/2026, em cima do arquivo medido em `relatorio-desempenho-omni-interno.md`: `assets/data_center/versions/omnicloud-3.2.7/omnicloud_3_2_7_hubs.glb`. Nada da sala, do glTF ou do cliente foi alterado. Os números novos são a malha por dentro: peças soltas, tamanho de cada triângulo e o que se repete entre os quatro núcleos.

A borracha não aceita um Decimate levado ao máximo. Ela já é um campo de peças miúdas. O que recupera quadro lá dentro é outro corte: luz de rack em malha de núcleo inteiro, a mesma geometria gravada quatro vezes, e as 672 chamadas dos pulsos.

## A borracha já está perto do chão

Um núcleo, malha `core-equipment_Borracha.001`: 44.276 triângulos, 68.802 vértices, caixa de 13,7 × 2,5 × 11,8 m. São 11.391 peças soltas. A maior tem 294 triângulos. A mediana da face tem 0,14 cm².

| Faixa da peça | Triângulos nesse núcleo | O que um Decimate faz |
| --- | --- | --- |
| Já é um quad (2 triângulos) | 18.290 | Não reduz. São 9.145 peças no mínimo. |
| 3 a 8 triângulos | 1.789 | Quase nada a tirar. |
| 9 a 20 | 2.941 | Margem curta. |
| 21 até 294 | 21.256 | Única faixa que ainda encolhe sem apagar a peça. |

Quarenta e um por cento da borracha já é um quad por peça. Levar o modificador “ao máximo” em cima da malha unida começa a apagar essas peças, porque não existe superfície lisa escondida dentro delas. A margem real está nos 21.256 triângulos de peças entre 21 e 294 faces: dá para enxugar essa faixa, e ela acaba quando a peça se aproxima de um quad. Os quatro núcleos repetem a mesma conta, então a borracha inteira é 177.104 triângulos, dos quais 73.160 já são quads.

Os quatro buffers são cópias da mesma caixa. A origem local é a mesma, `(-5,575, 0,215, -11,3)`, e a distribuição de peças é a mesma. As malhas no glTF são 135, 154, 173 e 192. Hoje o arquivo guarda a geometria quatro vezes.

## Onde o Decimate não entra

No mesmo núcleo, estas malhas também estão unidas por material e espalhadas pela caixa inteira. Cada ilha já é um quad:

| Malha | Triângulos | Peças | Maior peça |
| --- | --- | --- | --- |
| Turquesa | 14.580 | 7.290 | 2 triângulos |
| Concreto | 7.992 | 3.996 | 2 |
| Grafite | 6.588 | 3.294 | 2 |

São 58.320 triângulos por núcleo que só diminuem se a peça for removida ou desenhada menos vezes. Multiplicado pelos quatro núcleos: 116.640 triângulos. Turquesa sozinha, nos quatro, é o segundo bloco do relatório (58.320).

Ainda há superfície com folga, em volume pequeno perto do núcleo:

- Acesso turquesa: 63 peças de 60 triângulos, face mediana de 27 cm². 3.780 triângulos, cabe um Decimate moderado.
- Tecido amarelo: 18 peças de 72 triângulos, faces grandes. 1.296 triângulos.
- Marfim e o marfim OmniCloud: folhas finas (17 cm e 1 cm de espessura), mediana abaixo de 0,4 cm². 15.012 triângulos no núcleo. A folga está nas poucas peças de até 294 triângulos, no mesmo teto da borracha.

## O que atacar, na ordem em que o interior sente

### 1. As oito luzes de rack deixam de iluminar o núcleo inteiro

Cada núcleo tem duas luzes de intensidade 12 e alcance 12 m. A malha de borracha ocupa os 14 m da caixa. A luz que encosta nessa caixa calcula os 44 mil triângulos, e o mesmo vale para turquesa, grafite e concreto. Com os quatro núcleos visíveis no corredor, o pixel passa por várias dessas luzes.

Dois caminhos, e os dois podem conviver:

- Tirar as oito luzes de rack e ficar com a direcional e a ambiente que a sala já tem. O equipamento continua no lugar. A leitura de “rack aceso” fica mais chapada.
- Partir cada malha de material em faixas de rack, da ordem de 2 m, em vez da caixa de 14 m. Aí uma luz de 12 m pega a faixa ao lado, e a câmera no corredor deixa de rasterizar o núcleo que ficou atrás.

O cliente já tem uma terceira prova, sem exportar de novo. Em qualidade baixa o Hubs troca o material padrão por cor chapada (`convertStandardMaterial` em `services/hubs/src/utils/material-utils.js`) e a luz pontual sai da conta. Em qualidade média o material vira Phong e a luz continua. Os 11 fps medidos saíram com essas luzes ainda na conta.

### 2. Guardar o núcleo uma vez

Os quatro núcleos cabem no mesmo buffer, com quatro nós apontando para ele. Isso corta memória e o tamanho do arquivo na parte do equipamento. Com a câmera enxergando os quatro, o número de triângulos desenhados continua o mesmo: compartilhar buffer não é instância de GPU.

Instância de verdade (uma chamada de desenho por material, quatro cópias na placa) pede `EXT_mesh_gpu_instancing` ou um componente. Este cliente não referencia essa extensão. Enquanto a câmera vê o núcleo inteiro, fatiar a caixa (item 1) reduz mais quadro do que fundir os quatro buffers.

### 3. Enxugar só a faixa que ainda tem face sobrando

Na borracha, o alvo é a faixa de 21 a 294 triângulos: 21.256 por núcleo, 85.024 nos quatro. Um Decimate aplicado na malha unida, com razão baixa, come os quads junto e a leitura de cabo some. O corte seguro separa as peças, simplifica as que passam de 20 triângulos e devolve as outras como estão.

O ganho grande nessa malha, além desse enxugue, é trocar centenas de segmentos de cabo por uma faixa contínua por rack. Aí o quad deixa de ser a unidade. Isso é reconstrução, não um modificador.

Turquesa, grafite e concreto pedem a mesma decisão na origem: menos cartões por servidor. O modificador não tem o que colapsar.

### 4. Os pulsos viram uma chamada, ou ficam menos

672 objetos, uma malha de 48 triângulos compartilhada, 32.256 triângulos no total. O peso é a chamada de desenho (76% das chamadas da Omni), não a face.

Sem código novo, o corte é de quantidade: menos marcadores por lance de cabo, a animação `Dados_em_movimento_v3` continua no que sobrar. Com código, uma malha instanciada atualizada pelo mesmo clipe substitui as 672 chamadas. Fundir os 672 num objeto só apaga o movimento de cada um, porque cada canal anda por conta própria.

### 5. `doubleSided` fica nos cartões

86 dos 87 materiais desenham os dois lados. Nas peças de 2 triângulos (turquesa, grafite, concreto) os dois lados são o que faz o cartão aparecer de frente e de costas. Tirar `doubleSided` dessas malhas fura o equipamento quando a câmera muda de lado.

Onde a peça tem volume, um lado só basta e corta a rasterização pela metade nessa peça. Isso vem depois dos itens 1 a 3: em cima de 44 mil triângulos iluminados por várias luzes, meio lado ainda é pesado.

## O que quase não move os 11 fps

- Texturas: 5 imagens, 233 KB.
- Navmesh, cúpula, painel e medidores: juntos, menos de 5 mil triângulos.
- A fachada de 74.032 triângulos é uma chamada só e fica para a vista de fora, colada no prédio. Não é o que a câmera do corredor interno acrescenta.
- A animação dos pulsos roda na avenida também, e a avenida segue a 60 fps.

## Ordem prática, quando for para executar

1. Prova rápida no cliente: qualidade baixa, mesmo interior. Se o quadro sobe, a conta é luz e material, e o glTF pode perder as oito luzes de rack.
2. Fatiar as malhas de material por rack, para a luz e o frustum pegarem uma faixa.
3. Um buffer por material de equipamento, quatro nós.
4. Decimate só nas peças de borracha (e marfim) acima de 20 triângulos.
5. Reduzir pulsos, ou instanciá-los.
6. `doubleSided` só nas peças sem espessura.

## Estado em 18/11, depois da aplicação parcial

A sala publicada (`cidade_v21_hubs_nav.glb` em `jppNfDz`) já carrega a Omni otimizada. O arquivo isolado está em `omnicloud_3_2_7_hubs_opt.glb`. A sensação de navegação melhorou sobretudo por outro corte, fora desta lista: o chão de caminhada da calçada foi ligado à rampa e seguido até a porta.

| Item do plano | Situação |
| --- | --- |
| 1. Luzes de rack | Feito em parte. As oito luzes de rack saíram. Entrou uma pontual central (`Luz_central_racks`, intensidade 10, alcance 24 m). Guarita e CDN ficaram. No GLB isolado a ambiente sobe para 1,15; no GLB da cidade a ambient da Omni ainda aparece em 0,7. |
| 2. Um buffer por núcleo | Feito. As 13 famílias de material dos quatro núcleos apontam para o buffer do núcleo A. Borracha A–D usa o mesh 961. Compartilhar buffer não instancia na GPU; o ganho é de arquivo/memória e de uma só geometria simplificada. |
| 3. Decimate só acima de 20 faces | Feito na borracha. De 44.276 para cerca de 30.945 triângulos por núcleo. Tubos e quads miúdos foram mantidos. Turquesa, grafite e concreto não foram tocados. |
| 4. Pulsos em uma chamada | Feito no cliente. O nó raiz leva `instanced-pulses`. Os 672 nós e o clipe `Dados_em_movimento_v3` continuam; o componente esconde as malhas originais e desenha um `InstancedMesh`. Quantidade de marcadores não caiu. |
| 5. `doubleSided` seletivo | Não feito. Continuam 86 de 87 materiais. |
| Fatiar malha por faixa de rack | Feito. 11 malhas de equipamento do núcleo A (compartilhadas pelos quatro) viraram 52 faixas de ~2 m no eixo X. Script `fatiar_racks_v327.py`. Borracha: 1 → 7 primitivas. |
| Navmesh calçada → rampa → porta | Feito à parte. Era o bloqueio na entrada; não entra na conta de FPS, mas explica o passo livre. |

Ordem prática restante, se ainda precisar de quadro: decidir se a ambient da cidade sobe para 1,15; reduzir quantidade de pulsos se a instância não bastar; `doubleSided` só onde a peça tem volume.
