# Plano das seis skills no cliente Xepa

**29 de novembro de 2026 · branch `experiment/skills-gamedev-xepa`**

A branch parte do commit estável do cliente (`1fa221a11`) e da composição (`ef582a4`). O remoto `xepa` não autenticou neste ambiente; a referência local anterior estava 6 commits à frente e nenhum commit atrás. Os GLBs acima de 45 MB continuam no disco, listados em `docs/insumos/LEIA-ME.md`. Nenhum deles foi substituído.

## 1. Carregamento glTF

`bin/auditar-gltf-xepa.py` lê o chunk JSON dos GLBs. O cliente já registra Draco e KTX2 em `gltf-model-plus.js`. Nenhum arquivo lido usa essas extensões. Os avatares Xepa têm 9 animações e cerca de 1,5 mil triângulos. O skate tem 700 triângulos e nenhuma animação. O carregador do Hubs permanece o caminho de runtime. Não há versão nova de GLB.

## 2. Desempenho

A pista revisada é o maior custo lido: 923.626 triângulos, 155 MB, 78 MB de imagem, 1.257 primitivas. Não há imagem sem referência, então não houve GLB derivado. A rodada não publica um novo tempo de quadro. O p95 já medido na GTX 650 continua o critério antes de KTX2, LOD ou instancing.

## 3. Shader

A névoa com faixa ameixa segue ativa na sala. `?xepaFog=0` devolve o fundo publicado. `?xepaPulse` passa a animar a emissão dos materiais que já emitem, com um uniforme de tempo. Sem o parâmetro, o shader da sala não muda.

## 4. Materiais e luz

O céu procedural continua em sRGB. O tone mapping linear do renderer e o ACES do compositor não se acumulam: o ACES só entra com o pipeline HDR, e nesse modo o renderer fica sem tone mapping. Intensidades da three.js r155 não foram aplicadas ao fork r141. `rack-iluminacao-v1.glb` permanece a versão de materiais dos racks, com emissão em fibra, tela e LED.

## 5. Input, câmera e sensação do skate

O skate lê avançar, recuar e curvas pelas bindings, incluindo as setas. A câmera olha 0,4 m à frente do `skate_yaw`. A aterrissagem achata o shape por alguns quadros e não para o relógio da simulação. `skate.glb` não muda.

## 6. Contato e passo fixo

Cada quadro de até 50 ms vira no máximo quatro passos de 1/60. A 60 Hz continua um passo só. O raycast da pista, da rampa, do wheelbase e a gravidade permanecem. A pista publicada não ganha outro arquivo.

## Validação

`python3 bin/testar-skills-xepa.py` confere o passo fixo, o pulso opcional, as bindings e o avanço da câmera. Os seis revisores locais estão em `.cursor/agents/`: `xepa-gltf`, `xepa-desempenho`, `xepa-shader`, `xepa-materiais`, `xepa-skate-feel` e `xepa-fisica`.

A sala no Chrome, o celular e o headset não foram percorridos nesta rodada. O próximo ensaio visual é montar o skate na pista, soltar um ollie e abrir a mesma sala com `?xepaPulse`.
