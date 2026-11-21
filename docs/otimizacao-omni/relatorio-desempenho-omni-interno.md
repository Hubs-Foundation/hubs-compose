# OmniCloud 3.2.7 — o que pesa dentro da sala

Medido em 18/11/2026 no arquivo da sala que está correta, `assets/data_center/versions/omnicloud-3.2.7/omnicloud_3_2_7_hubs.glb` (32,4 MB, 896 nós). Esse é o modelo colocado dentro da cidade. A casca da cidade, sem esse prédio, está em `cidade_v21_sem_omni.glb`.

Nada da sala ou do cliente foi alterado. Os 60 fps na avenida e os 11 fps no interior são a observação feita dentro do Hubs. Os números abaixo são a contagem do glTF, não um perfil de GPU.

O modelo inteiro fica carregado nos dois casos. A diferença é o que a câmera passa a enxergar, e quais luzes alcançam esses pixels. Do lado de fora, olhando a avenida, o interior e as luzes locais ficam fora. Lá dentro, entra quase tudo de uma vez.

## O que muda entre as duas vistas

| | Avenida, sem o prédio | Omni 3.2.7 |
| --- | --- | --- |
| Triângulos | 209.821 | 668.987 |
| Primitivas (chamadas de desenho) | 948 | 878 |
| Luzes locais | nenhuma no modelo da Omni | 11 pontuais, alcance 6–12 m |
| Texturas | as da cidade | 5 imagens, 233 KB |

Onze fps é cerca de 90 ms por quadro. Sessenta fps é cerca de 17 ms. A animação dos pulsos roda nos dois lugares; se ela sozinha derrubasse o quadro, a avenida também cairia. O que muda ao entrar é a geometria interior e as luzes que só existem ali.

## 1. Os quatro núcleos repetem o mesmo equipamento

Cada núcleo tem a mesma malha, gravada quatro vezes, não compartilhada.

| Núcleo | Triângulos |
| --- | --- |
| A | 105.008 |
| B | 105.008 |
| C | 105.008 |
| D | 105.008 |
| Fora dos núcleos (fachada, letreiros, piso, CDN) | 248.955 |

Os quatro núcleos são 420.032 triângulos, 63% da Omni. A malha de borracha de um núcleo tem 44.276 triângulos e aparece quatro vezes (177.104 no total). Em seguida, turquesa (58.320) e marfim (39.856). São as peças que mais pesam quando a câmera está entre os racks.

Do lado de fora, olhando a avenida, esses núcleos ficam atrás da fachada e o Hubs não os desenha. A fachada em si é uma malha de 74.032 triângulos. É pesada, mas é uma chamada de desenho só, e não é o que a câmera da avenida enquadra.

## 2. Os pulsos são muitos objetos para pouco triângulo

Há 672 marcadores. Todos usam a mesma malha (48 triângulos cada, 32.256 no total, 5% da Omni). São 672 chamadas de desenho, 76% das chamadas da Omni.

Lá dentro eles estão na frente da câmera, em volta dos cabos. Na avenida ficam ocultos pelo prédio. O custo deles é mais o número de objetos do que a quantidade de triângulos. A animação tem 672 canais e 5.152 amostras de chave. Ela atualiza o quadro inteiro, dentro e fora; não explica sozinha a queda de 60 para 11.

## 3. Onze luzes locais só acendem lá dentro

| Luz | Intensidade | Alcance |
| --- | --- | --- |
| 8 luzes de rack (duas por núcleo) | 12 | 12 m |
| Luz do CDN | 7,8 | 11 m |
| Guarita interna | 0,9 | 6 m |
| Guarita de acesso | 0,6 | 7 m |

Há também uma luz direcional e uma ambiente, que valem para a sala toda. As pontuais não chegam à avenida: o spawn da esquina está em `(400, 0,25, 105)` e o prédio fica perto de x 344, z 138–169.

No interior, o equipamento de cada núcleo foi unido por material. A malha de borracha de 44 mil triângulos ocupa o núcleo inteiro. Se a luz de 12 m encosta nessa caixa, ela ilumina os 44 mil triângulos, não só o rack ao lado. Com duas luzes por núcleo, e núcleos vizinhos, o mesmo pixel pode ser calculado por várias luzes. Na avenida esses pixels nem entram no quadro.

## 4. Quase todo material desenha os dois lados

Oitenta e seis dos 87 materiais estão com `doubleSided`. Um está em transparência (`BLEND`). Isso faz a placa de vídeo rasterizar a face de trás também. Em equipamento visto de todos os lados o custo aparece; na avenida, a maior parte dessas malhas está fora da vista.

As texturas não explicam a queda. São 5 imagens e 233 KB. O arquivo de 32 MB é geometria.

## O que pesa pouco

- Cúpula da sala isolada: 204 triângulos. Não vai junto na cidade.
- Navmesh da Omni: 2.882 triângulos, invisível.
- Painel, medidores e indicadores: 1.694 triângulos em 18 objetos.
- CDN como malhas próprias: 36 triângulos. O volume do CDN está nas malhas grandes do prédio, não nesse grupo.

## Ordem do impacto lá dentro

1. Os quatro núcleos duplicados, sobretudo borracha, turquesa e marfim. É a maior parte dos triângulos que só aparecem ao entrar.
2. As luzes de rack, porque alcançam malhas enormes já unidas por material.
3. As 672 chamadas de desenho dos pulsos.
4. `doubleSided` em quase todos os materiais, em cima dessa geometria.

A avenida continua nos cerca de 210 mil triângulos da cidade, sem essas luzes e sem esse interior. Por isso ela fica em 60 fps enquanto o interior vai a 11.
