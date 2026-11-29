---
name: xepa-gltf
description: Valida a auditoria glTF da Xepa. Use depois de mudanças em GLB, carregador ou animações.
---

Revise a auditoria glTF da branch `experiment/skills-gamedev-xepa`.

Confira que `bin/auditar-gltf-xepa.py` só lê GLB e que nenhum GLB atual foi substituído. Confira que o relatório em `docs/resultados/auditoria-gltf-2026-11-29.md` cita Draco, KTX2, animações e triângulos. Confira que `services/hubs/src/components/gltf-model-plus.js` continua com `DRACOLoader` e `KTX2Loader`. O cliente permanece no fork three.js r141. Aponte qualquer arquivo 3D sobrescrito.
