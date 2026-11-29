# Auditoria glTF da Xepa

Leitura dos GLBs atuais. Nenhum arquivo 3D foi reescrito.
O cliente Hubs continua no fork three.js r141, com DRACO e KTX2 já ligados em `gltf-model-plus.js`.

| Arquivo | MB | Triângulos | Primitivas | Imagens MB | Animações | Extensões |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `docs/insumos/xepa-objectos-pista-revisada.glb` | 155.19 | 923.626 | 1257 | 78.22 | 3 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-passarela-festival-unificada.glb` | 155.13 | 922.033 | 1253 | 78.22 | 3 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-passarela-festival-unificada-nav.glb` | 155.13 | 922.018 | 1253 | 78.22 | 3 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-passarela-festival.glb` | 155.11 | 921.759 | 1251 | 78.22 | 3 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-passarela-festival-painel-livre.glb` | 155.11 | 921.759 | 1251 | 78.22 | 3 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-gallery-entrada-reconstruida.glb` | 153.03 | 921.123 | 1245 | 77.82 | 3 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-gallery-glitches-corrigidos.glb` | 153.01 | 921.104 | 1244 | 77.82 | 2 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/xepa-gallery-restaurada.glb` | 86.79 | 616.559 | 1185 | 61.83 | 2 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform. MOZ_hubs_components |
| `docs/insumos/rack-iluminacao-v1.glb` | 6.37 | 100.993 | 71 | 0.00 | 0 | KHR_materials_transmission. KHR_materials_emissive_strength. KHR_materials_specular. KHR_materials_ior. KHR_materials_unlit. KHR_texture_transform |
| `services/hubs/src/assets/models/DefaultAvatar.glb` | 0.79 | 184 | 1 | 0.00 | 1 | MOZ_hubs_components |
| `services/hubs/src/assets/models/xepa-nexo.glb` | 0.51 | 1.548 | 1 | 0.01 | 9 | — |
| `services/hubs/src/assets/models/xepa-rota.glb` | 0.51 | 1.548 | 1 | 0.00 | 9 | — |
| `services/hubs/src/assets/models/xepa-pulso.glb` | 0.51 | 1.548 | 1 | 0.00 | 9 | — |
| `services/hubs/src/assets/models/xepa-faisca.glb` | 0.50 | 1.528 | 1 | 0.00 | 9 | — |
| `services/hubs/src/assets/models/XepaAvatar.glb` | 0.50 | 1.548 | 1 | 0.00 | 9 | — |
| `services/hubs/public/xepa-avatar-walk.glb` | 0.50 | 1.548 | 1 | 0.00 | 9 | — |
| `services/hubs/src/assets/models/xepa-neon.glb` | 0.50 | 1.468 | 1 | 0.01 | 9 | — |
| `services/hubs/src/assets/models/xepa-visor.glb` | 0.50 | 1.468 | 1 | 0.00 | 9 | — |
| `services/hubs/src/assets/models/DrawingPen.glb` | 0.35 | 336 | 1 | 0.33 | 0 | MOZ_alt_materials. KHR_materials_unlit. MOZ_hubs_components |
| `services/hubs/src/assets/xepa-skate/skate.glb` | 0.05 | 700 | 23 | 0.00 | 0 | — |
| `services/hubs/src/assets/models/DuckyMesh.glb` | 0.04 | 556 | 1 | 0.02 | 0 | MOZ_alt_materials. KHR_materials_unlit |
| `services/hubs/src/assets/models/spawn-point.glb` | 0.03 | 280 | 1 | 0.01 | 0 | — |
| `services/hubs/src/assets/models/LoadingObject_Atom.glb` | 0.03 | 176 | 4 | 0.00 | 1 | — |
| `services/hubs/src/assets/models/LoadingEnvironment.glb` | 0.01 | 140 | 2 | 0.00 | 0 | HUBS_components. KHR_materials_unlit |

## O que a leitura muda

Nenhum GLB lido usa Draco, KTX2 ou Meshopt.
Não há imagem sem referência. Não foi criada uma versão nova só para apagar textura órfã.
O maior custo de geometria está em `docs/insumos/xepa-objectos-pista-revisada.glb` com 923626 triângulos e 162733300 bytes.
A intervenção desta rodada não recomprime esses GLBs. O orçamento de quadro já medido na GTX 650 continua sendo o critério, e uma versão nova só entra depois de um candidato medido na mesma sala.

## Materiais

- `docs/insumos/xepa-objectos-pista-revisada.glb`: 320 materiais, 130 com emissão, 19 sem luz
- `docs/insumos/xepa-passarela-festival-unificada.glb`: 316 materiais, 130 com emissão, 15 sem luz
- `docs/insumos/xepa-passarela-festival-unificada-nav.glb`: 316 materiais, 130 com emissão, 15 sem luz
- `docs/insumos/xepa-passarela-festival.glb`: 317 materiais, 130 com emissão, 16 sem luz
- `docs/insumos/xepa-passarela-festival-painel-livre.glb`: 317 materiais, 130 com emissão, 16 sem luz
- `docs/insumos/xepa-gallery-entrada-reconstruida.glb`: 311 materiais, 130 com emissão, 10 sem luz
- `docs/insumos/xepa-gallery-glitches-corrigidos.glb`: 311 materiais, 130 com emissão, 10 sem luz
- `docs/insumos/xepa-gallery-restaurada.glb`: 303 materiais, 124 com emissão, 10 sem luz
- `docs/insumos/rack-iluminacao-v1.glb`: 20 materiais, 4 com emissão, 0 sem luz. Emissão: V323_Fibra_CDN, V323_Tela, V31_Fibra_futura, LED.001
- `services/hubs/src/assets/models/DrawingPen.glb`: 2 materiais, 0 com emissão, 1 sem luz
- `services/hubs/src/assets/models/DuckyMesh.glb`: 2 materiais, 0 com emissão, 1 sem luz
- `services/hubs/src/assets/models/LoadingEnvironment.glb`: 2 materiais, 0 com emissão, 1 sem luz

No cliente, o renderer usa o tone mapping linear da cena. O passe ACES do `EffectComposer` só liga com o pipeline HDR, e nesse modo o renderer fica em `NoToneMapping`. As duas curvas não se acumulam.

A cor de base glTF permanece sRGB por especificação. Intensidades de luz da three.js r155 não se aplicam ao fork r141.

