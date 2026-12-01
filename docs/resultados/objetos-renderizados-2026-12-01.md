# Objetos temporários renderizados na sala Xepa

**1 de dezembro de 2026 · Comparação exploratória**

Sala `mGXpv4X`, cena `xEqvQ4C`, build `hub-0c363b0b8fb6ce478a37`. Chrome headless em Windows, GTX 650 via ANGLE/D3D11, modo direto, buffer 1280 × 624 e um participante indicado. O navegador começou com perfil novo. A medição de objetos começou no lobby após a malha de navegação estar pronta e a imagem estabilizar. A câmera fixa estava aproximadamente em `(336,58; 4,57; 109,42)`.

O runner usa a mesma malha instanciada no renderizador do Hubs para os dois motores. Ammo ou Jolt simula o lote em um Worker local, envia posições e rotações e a página atualiza as matrizes das instâncias. O piso da simulação pertence à bancada. As caixas ficam diante da câmera e não participam da física nativa nem da sincronização multiplayer da sala. O renderizador chamou `onAfterRender` da malha enquanto ela estava presente. Após a remoção, o runner descarta a malha, a geometria e o material.

Três repetições com ordem alternada para 50 e 500 caixas. Cada janela tem 25 frames de referência antes da criação, 150 passos solicitados e sincronizados com quadros do navegador, remoção e 25 frames após a remoção. Os passos físicos são de 1/60 s. A métrica principal é P95 de quadro durante movimento. P99 e máximos observados ajudam a identificar picos. O orçamento inicial é 16,67 ms para 60 FPS. Capturamos tempos internos do Worker, ida e volta e aplicação das poses. A GPU não foi cronometrada nesta bancada.

## Resultados

- **50 caixas.** P95 de quadro durante movimento de 16,7–16,8 ms nas seis janelas. A criação ficou entre 0,7 e 1,1 ms e a remoção entre 0,1 e 0,7 ms. A diferença variou por rodada.
- **500 caixas.** P95 de quadro de 16,8 / 16,7 / 16,8 ms no Ammo e 16,8 / 16,8 / 16,8 ms no Jolt. P99 de 16,8 ms em todas as rodadas. A remoção levou 7,6 / 2,1 / 1,8 ms no Ammo e 0,7 / 0,6 / 1,5 ms no Jolt. A criação levou 4,7 / 4,0 / 3,7 ms e 3,9 / 4,2 / 6,6 ms, respectivamente.
- **500 caixas, Worker e sincronização.** O P95 de passo foi 3,5 / 2,6 / 3,1 ms no Ammo e 4,2 / 3,8 / 3,9 ms no Jolt. O P95 de ida e volta foi 10,5 / 3,1 / 4,1 ms e 4,7 / 5,3 / 4,3 ms. Aplicar as poses teve P95 de 0,1 ms em todas as rodadas.

As 12 janelas mantiveram aproximadamente 60 FPS durante movimento. A malha registrou 149–159 callbacks de render por janela durante sua presença. O descarte de 500 corpos favoreceu o Jolt nas três rodadas, na mesma direção do [ensaio isolado](ciclos-corpos-2026-12-01.md). O passo físico durante este protocolo favoreceu Ammo. A diferença de descarte não mudou o FPS observado neste lobby. A cadência de aproximadamente 60 FPS e a duração curta limitam a conclusão. Multiplayer, objetos com materiais diferentes e salas com menos folga de quadro permanecem fora do recorte.

Importei e conferi as seis janelas de 500 caixas no perfil desktop, direto, 1280 × 624 do Admin, na build registrada acima. Elas aparecem entre 17:43:12 e 17:43:40, com 200–210 intervalos válidos. Cada importação contém os intervalos de quadro, com os tempos de Worker e as fases preservados na série bruta. A série bruta também inclui as seis rodadas de 50 caixas. A entrada inicial até a malha de navegação levou 12,21 s, medida separadamente. [Admin da sala](https://hubs.local:4000/admin#/performance?room=mGXpv4X) · [Série bruta](objetos-renderizados-2026-12-01.json)
